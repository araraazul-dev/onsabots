"""Render free web service: runs BOTH bots in threads + a tiny HTTP health endpoint.

Render free web services spin down after 15 min without inbound traffic; a loop here
pings the service's own public URL every 10 min to keep it awake (RENDER_EXTERNAL_URL
is set automatically by Render). Bots use long polling (outbound), so no webhook needed.

Env vars (set in the Render dashboard):
  BOT_TOKEN_BR  - token of @onsinhabot
  BOT_TOKEN_EN  - token of @onsinhasbot
  PORT          - set by Render automatically

State note: Render free has an ephemeral filesystem, so JSON state (offsets, /topicos
prefs) resets on redeploy/spin-down. On boot with no saved offset we skip the update
backlog so nobody gets burst replies.
"""
import json, os, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

from promo_agg.bot_hub import Bot

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

BOTS = {}   # handle -> Bot (para o hook /post-hook)

def make_bot(handle, token):
    b = Bot.__new__(Bot)
    from promo_agg.bot_hub import HANDLES
    b.handle, b.lang = handle, HANDLES[handle]
    b.token = token
    b.api = f"https://api.telegram.org/bot{token}"
    b.offset_file = os.path.join(DATA_DIR, f"{handle}_offset.txt")
    b.subs_file = os.path.join(DATA_DIR, f"{handle}_subs.json")
    b.pending_file = os.path.join(DATA_DIR, f"{handle}_pending_desconto.json")
    os.makedirs(DATA_DIR, exist_ok=True)
    return b

def run_bot(handle, token):
    b = make_bot(handle, token)
    BOTS[handle] = b
    try:
        b.offset = int(open(b.offset_file).read().strip())
    except Exception:
        # fresh boot (ephemeral fs): skip backlog so old messages don't get burst replies
        try:
            r = b.call("getUpdates", offset=-1, timeout=0)
            b.offset = (r["result"][-1]["update_id"] + 1) if r.get("result") else 0
        except Exception:
            b.offset = 0
        b._save(b.offset_file, b.offset)
    cmds = (b.__class__.__dict__.get("COMMANDS_BR"), b.__class__.__dict__.get("COMMANDS_EN"))
    from promo_agg.bot_hub import COMMANDS_BR, COMMANDS_EN
    try:
        r = b.call("setMyCommands", commands=json.dumps([{"command": c, "description": "\u200b" + d} for c, d in (COMMANDS_BR if b.lang == "br" else COMMANDS_EN)]))
        print(f"{handle} setMyCommands: {r.get('ok')}", flush=True)
    except Exception as e:
        print("setMyCommands error:", e, flush=True)
    print(f"{handle} polling from offset {b.offset}", flush=True)
    while True:
        try:
            r = b.call("getUpdates", offset=b.offset, timeout=30, allowed_updates='["message","message_reaction"]')
            for upd in r.get("result", []):
                b.offset = upd["update_id"] + 1
                b._save(b.offset_file, b.offset)
                if upd.get("message_reaction"):
                    try:
                        from promo_agg import notify_engine
                        notify_engine.handle_reaction(b, upd["message_reaction"])
                    except Exception as e:
                        print("notify_engine reaction error:", e, flush=True)
                msg = upd.get("message")
                if msg and msg.get("chat", {}).get("type") in ("supergroup", "group") and _is_join_leave(msg):
                    # clean service: apaga "fulano entrou/saiu do grupo" (precisa ser admin com permissao de apagar)
                    try:
                        r = b.call("deleteMessage", chat_id=msg["chat"]["id"], message_id=msg["message_id"])
                        print(f"clean service {msg['chat']['id']}/{msg['message_id']}: {r.get('ok')} {r.get('description','')}", flush=True)
                    except Exception as e:
                        print("clean service error:", e, flush=True)
                    continue
                if msg and msg.get("chat", {}).get("type") in ("supergroup", "group") and _group_command(b, msg):
                    # comando explicito "/cmd@bot" em grupo: so comandos de conteudo (sem inscricao/notificacao)
                    try:
                        b.group_mode = True
                        b.dispatch(msg)
                    except Exception as e:
                        print("group handler error:", e, flush=True)
                    finally:
                        b.group_mode = False
                elif msg and msg.get("chat", {}).get("type") in ("supergroup", "group"):
                    try:
                        from promo_agg import notify_engine
                        notify_engine.handle_group_post(b, msg)
                    except Exception as e:
                        print("notify_engine error:", e, flush=True)
                elif msg and msg.get("chat", {}).get("type") == "private":
                    try:
                        b.dispatch(msg)
                    except Exception as e:
                        print("handler error:", e, flush=True)
        except Exception as e:
            print("poll error:", e, flush=True)
            time.sleep(5)

GROUP_CMDS = {"/start", "/tarot", "/1carta", "/3cartas", "/7cartas", "/simounao", "/1card", "/3cards", "/7cards", "/yesorno",
              "/ururu", "/temis", "/malu", "/ratazano", "/onsinhaonline", "/socials"}

def _is_join_leave(msg):
    return bool(msg.get("new_chat_members") or msg.get("left_chat_member"))


def _group_command(b, msg):
    """Em grupo so responde a comando de conteudo enderecado a ESTE bot (/cmd@handle); nada de inscricao/notificacao."""
    text = (msg.get("text") or "").strip()
    if not text.startswith("/"):
        return False
    first = text.split()[0].lower()
    if "@" not in first:
        return False
    cmd, _, who = first.partition("@")
    return who == b.handle.lower() and cmd in GROUP_CMDS

class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")

    def do_POST(self):
        """Hook de publicacao: o Telegram nao entrega ao bot as mensagens que ELE MESMO ou outros bots postam, entao quem posta
        (agente de posts, via @onsinhabot/@onsinhasbot) avisa aqui logo depois de enviar. POST /post-hook, header
        'Authorization: Bearer <HOOK_SECRET>' (variavel de ambiente no Render; segredo proprio do hook, nao o token do Telegram), JSON:
        {"bot":"onsinhabot","chat_id":-100..,"message_id":N,"text":"...","entities":[{type,offset,length}],"message_thread_id":T,"media_group_id":"..."}
        (foto com legenda: mande a legenda em "text"/"entities"). Roda o mesmo caminho de um post dela: notificacoes por modo + /hot."""
        import hmac
        ok, code = False, 400
        try:
            if self.path.split("?")[0] != "/post-hook":
                code = 404; raise ValueError
            n = int(self.headers.get("Content-Length", "0"))
            d = json.loads(self.rfile.read(min(n, 65536)) or b"{}")
            b = BOTS.get(d.get("bot"))
            secret = os.environ.get("HOOK_SECRET", "")
            auth = self.headers.get("Authorization", "")
            if not secret or not b or not hmac.compare_digest(auth, "Bearer " + secret):
                code = 403; raise ValueError   # sem HOOK_SECRET configurado = hook desligado; o token do Telegram NAO vale
            from promo_agg import notify_engine
            msg = notify_engine.synthetic_post(d)
            if msg is None:
                raise ValueError
            notify_engine.handle_hook_post(b, msg)
            ok, code = True, 200
        except Exception as e:
            if code == 400:
                print("post-hook error:", type(e).__name__, flush=True)
        self.send_response(code); self.end_headers(); self.wfile.write(b"ok" if ok else b"no")
    def log_message(self, *a): pass

def keep_alive(url):
    while True:
        time.sleep(600)
        try:
            urllib.request.urlopen(url, timeout=15).read()
        except Exception as e:
            print("self-ping failed:", e, flush=True)

if __name__ == "__main__":
    from promo_agg import state_sync
    try:
        state_sync.restore()
    except Exception as e:
        print("state_sync restore error:", e, flush=True)
    if state_sync.enabled():
        threading.Thread(target=state_sync.loop, daemon=True).start()
    t_br = os.environ["BOT_TOKEN_BR"]
    t_en = os.environ["BOT_TOKEN_EN"]
    threading.Thread(target=run_bot, args=("onsinhabot", t_br), daemon=True).start()
    threading.Thread(target=run_bot, args=("onsinhasbot", t_en), daemon=True).start()
    ext = os.environ.get("RENDER_EXTERNAL_URL")
    if ext:
        threading.Thread(target=keep_alive, args=(ext,), daemon=True).start()
    port = int(os.environ.get("PORT", "10000"))
    print(f"health endpoint on :{port}", flush=True)
    HTTPServer(("0.0.0.0", port), Health).serve_forever()
