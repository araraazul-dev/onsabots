"""Motor de notificacoes: posts DELA nos grupos -> DM aos assinantes (modo / palavras / topicos).
Fonte (48907308, 48907978): posts publicados por ela nos 3 grupos. BR bot ve o grupo BR; EN bot ve US e UK.
Seguro por padrao: DRY-RUN (NOTIFY_LIVE != "1") so entrega pra ela mesma (se assinante); os demais ficam no log.
Regras de modo (HIPOTESES minhas, a confirmar):
  all     = todo post (inclusive silenciados)
  regular = so posts "nao silenciados" = posts em que ELA reage com o emoji (padrao 🔥); a DM sai na reacao
  single  = so em horario de pico (almoco/fim do dia, fuso do grupo, configuravel), 1 por dia
  recap   = nada aqui (resumo semanal e outro job)
  palavra-chave (/custom) = notifica sempre que a palavra aparece, em qualquer modo, sem contar no limite diario
  topicos escolhidos (/topicos) filtram os posts; sem escolha = todos."""
import json, os, re, time, unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo

HER_ID = 5072451765
WATCH = {  # bot handle -> {chat_id: (regiao, fuso, mapa de topicos)}
    "onsinhabot": {-1005612336690: ("BR", "America/Sao_Paulo")},
    "onsinhasbot": {-1005886852416: ("US", "America/New_York"), -1005982292417: ("UK", "Europe/London")},
}
CONFIG_FILE = os.path.join(os.path.dirname(__file__), "data", "notify_config.json")
# SUPOSICAO (48927987/48928472): pico = almoco e fim do dia, no fuso de cada grupo. Sobrescreva em data/notify_config.json:
# {"peak_windows": [["12:00","14:00"],["18:00","21:00"]], "reaction_emoji": "🔥", "authorized_reactors": [5072451765]}
DEFAULT_CONFIG = {"peak_windows": [["12:00", "14:00"], ["18:00", "21:00"]],
                  "reaction_emoji": "🔥",          # reacao dela = post "nao silenciado" (48934402). So conta em post dos grupos vigiados
                  "authorized_reactors": [HER_ID], # ids que podem marcar (ela e quem ela definir)
                  "regular_daily_safety_cap": 8,
                  "test_recipients": [HER_ID, 7880647130]}  # em dry-run so estes recebem DM de verdade   # trava de seguranca por pessoa/dia (ela mira 3-5)

def config():
    c = dict(DEFAULT_CONFIG)
    try:
        c.update(json.load(open(CONFIG_FILE)))
    except Exception:
        pass
    return c

def in_peak(tz, now=None):
    now = now or datetime.now(ZoneInfo(tz))
    hm = now.strftime("%H:%M")
    return any(a <= hm < b for a, b in config()["peak_windows"])
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
LOG_FILE = os.path.join(DATA_DIR, "notify_log.json")
STATE_FILE = os.path.join(DATA_DIR, "notify_state.json")

def _norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", (s or "").lower()) if unicodedata.category(c) != "Mn").strip()

def _load(p, d):
    try:
        return json.load(open(p))
    except Exception:
        return d

def _save(p, v):
    os.makedirs(DATA_DIR, exist_ok=True)
    tmp = p + ".tmp"
    json.dump(v, open(tmp, "w"), ensure_ascii=False)
    os.replace(tmp, p)

def topic_key(region, thread_id):
    from . import categories as c
    ids = {"BR": c.BR_TOPIC_IDS, "US": c.US_TOPIC_IDS, "UK": c.UK_TOPIC_IDS}[region]
    for k, v in ids.items():
        if v == thread_id:
            return k
    return None

def post_info(handle, msg):
    """None se a msg nao e um post dela num grupo vigiado; senao dict com os dados do post."""
    chat = msg.get("chat", {})
    w = WATCH.get(handle, {}).get(chat.get("id"))
    if not w or (msg.get("from") or {}).get("id") != HER_ID:
        return None
    if msg.get("forum_topic_created") or msg.get("forum_topic_edited") or msg.get("pinned_message"):
        return None
    text = msg.get("text") or msg.get("caption") or ""
    if not text and not (msg.get("photo") or msg.get("video") or msg.get("document")):
        return None
    region, tz = w
    tid = msg.get("message_thread_id") if msg.get("is_topic_message") else None
    cid = str(chat["id"])[4:]  # -100xxxx -> xxxx
    link = f"https://t.me/c/{cid}/{tid}/{msg['message_id']}" if tid else f"https://t.me/c/{cid}/{msg['message_id']}"
    return {"region": region, "tz": tz, "text": text, "topic": topic_key(region, tid) if tid else None,
            "link": link, "media_group": msg.get("media_group_id"), "chat": chat["id"], "mid": msg["message_id"]}

def decide(entry, post, day_count):
    """-> (notificar?, motivo)."""
    low = _norm(post["text"])
    for kw in entry.get("keywords", []) or []:
        k = _norm(kw if isinstance(kw, str) else kw.get("kw", ""))
        if k and k in low:
            return True, f"palavra:{k}"
    topics = entry.get("topics")
    if topics and "todos" not in topics and post["topic"]:
        if post["topic"] not in {_norm(t) for t in topics}:
            return False, "topico fora da escolha"
    mode = entry.get("mode")
    if mode == "all":
        return True, "all"
    if mode == "single":
        if post.get("peak") and day_count < 1:
            return True, "single (pico)"
        return False, "single fora do pico" if not post.get("peak") else "single ja recebeu hoje"
    if mode == "regular":  # so notifica quando ela reage (handle_reaction), nao no post
        return False, "regular: espera reacao"
    return False, f"modo {mode} nao notifica por post"

def message_text(lang, post):
    snippet = re.sub(r"\s+", " ", post["text"]).strip()[:220]
    topic = post["topic"] or ""
    head = ("novo post" if lang == "br" else "new post") + (f" em #{topic}" if topic else "")
    return "\n".join(x for x in (head, snippet, post["link"]) if x)

def handle_group_post(bot, msg):
    info = post_info(bot.handle, msg)
    if not info:
        return
    if info["media_group"]:  # album = 1 notificacao so
        seen = _load(STATE_FILE, {}).setdefault("albums", {})
        if info["media_group"] in seen:
            return
    state = _load(STATE_FILE, {"counts": {}, "albums": {}})
    if info["media_group"]:
        state.setdefault("albums", {})[info["media_group"]] = time.time()
        state["albums"] = {k: v for k, v in state["albums"].items() if time.time() - v < 86400}
    posts = state.setdefault("posts", {})  # cache pra reacao (o update de reacao nao traz o texto)
    posts[f"{info['chat']}:{info['mid']}"] = {k: info[k] for k in ("region", "tz", "text", "topic", "link")}
    for k in sorted(posts, key=lambda x: int(x.split(":")[1]))[:-300]:
        posts.pop(k, None)
    now_local = datetime.now(ZoneInfo(info["tz"]))
    info["peak"] = in_peak(info["tz"], now_local)
    day = now_local.strftime("%Y-%m-%d")
    counts = state.setdefault("counts", {})
    subs = _load(bot.subs_file, {})
    live = os.environ.get("NOTIFY_LIVE") == "1"
    log = _load(LOG_FILE, [])
    for uid, entry in subs.items():
        if not isinstance(entry, dict):
            continue
        # por regiao (48909071): so recebe do SEU grupo. BR bot = BR; EN bot: entry["region"] = "US" ou "UK"
        user_region = "BR" if bot.handle == "onsinhabot" else (entry.get("region") or "").upper()
        if user_region != info["region"]:
            if not user_region:
                log.append({"t": datetime.utcnow().isoformat(timespec="seconds"), "bot": bot.handle, "user": uid,
                            "motivo": "sem regiao escolhida", "entregue": False, "live": live, "post": info["link"]})
            continue
        key = f"{bot.handle}:{uid}:{day}"
        ok, why = decide(entry, info, counts.get(key, 0))
        if not ok:
            continue
        if not why.startswith("palavra"):
            counts[key] = counts.get(key, 0) + 1
        delivered = False
        if live or int(uid) in config().get("test_recipients", [HER_ID, 7880647130]):
            try:
                bot.call("sendMessage", chat_id=int(uid), text=message_text(bot.lang, info), disable_web_page_preview="true")
                delivered = True
            except Exception as e:
                why += f" (envio falhou: {e})"
        log.append({"t": datetime.utcnow().isoformat(timespec="seconds"), "bot": bot.handle, "user": uid,
                    "motivo": why, "entregue": delivered, "live": live, "post": info["link"]})
    _save(STATE_FILE, state)
    _save(LOG_FILE, log[-500:])


def handle_reaction(bot, rx):
    """update message_reaction: reacao autorizada com o emoji marcador num post vigiado -> DM aos assinantes 'regular'.
    Fonte: user = quem reagiu (ausente se anonimo, entao actor_chat); doc oficial MessageReactionUpdated."""
    cfg = config()
    chat_id = (rx.get("chat") or {}).get("id")
    if chat_id not in WATCH.get(bot.handle, {}):
        return
    uid = (rx.get("user") or {}).get("id")
    if uid not in cfg["authorized_reactors"]:   # anonimo (actor_chat) ou outra pessoa: ignora
        return
    emojis = lambda lst: {r.get("emoji") for r in lst or [] if r.get("type") == "emoji"}
    if cfg["reaction_emoji"] not in emojis(rx.get("new_reaction")) or cfg["reaction_emoji"] in emojis(rx.get("old_reaction")):
        return
    state = _load(STATE_FILE, {"counts": {}, "albums": {}})
    key = f"{chat_id}:{rx['message_id']}"
    post = state.get("posts", {}).get(key)
    log = _load(LOG_FILE, [])
    if not post:  # post anterior ao boot: sem texto/topico, notifica so com o link (sem efeito colateral no grupo)
        region, tz = WATCH[bot.handle][chat_id]
        cid = str(chat_id)[4:]
        post = {"region": region, "tz": tz, "text": "", "topic": None, "link": f"https://t.me/c/{cid}/{rx['message_id']}"}
        log.append({"t": datetime.utcnow().isoformat(timespec="seconds"), "bot": bot.handle,
                    "motivo": "reacao em post nao visto: segue so com link", "post": key})
    marked = state.setdefault("marked", {})
    if key in marked:  # ja notificado por essa marcacao
        return
    marked[key] = time.time()
    state["marked"] = {k: v for k, v in marked.items() if time.time() - v < 7 * 86400}
    now_local = datetime.now(ZoneInfo(post["tz"]))
    day = now_local.strftime("%Y-%m-%d")
    counts = state.setdefault("counts", {})
    live = os.environ.get("NOTIFY_LIVE") == "1"
    for u, entry in _load(bot.subs_file, {}).items():
        if not isinstance(entry, dict) or entry.get("mode") != "regular":
            continue
        user_region = "BR" if bot.handle == "onsinhabot" else (entry.get("region") or "").upper()
        if user_region != post["region"]:
            continue
        topics = entry.get("topics")
        if topics and "todos" not in topics and post["topic"] and post["topic"] not in {_norm(t) for t in topics}:
            continue
        ckey = f"{bot.handle}:{u}:{day}:regular"
        if counts.get(ckey, 0) >= cfg["regular_daily_safety_cap"]:
            continue
        counts[ckey] = counts.get(ckey, 0) + 1
        delivered = False
        if live or int(u) in cfg.get("test_recipients", [HER_ID, 7880647130]):
            try:
                bot.call("sendMessage", chat_id=int(u), text=message_text(bot.lang, post), disable_web_page_preview="true")
                delivered = True
            except Exception as e:
                pass
        log.append({"t": datetime.utcnow().isoformat(timespec="seconds"), "bot": bot.handle, "user": u,
                    "motivo": "regular (reacao)", "entregue": delivered, "live": live, "post": post["link"]})
    _save(STATE_FILE, state)
    _save(LOG_FILE, log[-500:])
