"""Bot hub runner - long polling for @onsinhabot (BR) and @onsinhasbot (gringo).
Spec: README "Bot (hub: welcome + commands)". Texts: bot_texts.py (BR exact, EN drafts pending her review).
Content slots (photos/links of ururu, temis, malu, ratazano, onsinhaonline list) pending her - CONTENT below.
Tokens come from the vault, passed as a file path: BOT_TOKEN_FILE env or argv[2]. Never in the repo.

Run: python3 -m promo_agg.bot_hub onsinhabot /path/to/tokenfile
"""
import json, os, sys, time, urllib.parse, urllib.request

HANDLES = {"onsinhabot": "br", "onsinhasbot": "en"}
DESCONTOS_ON = os.environ.get("DESCONTOS_ON") == "1"
_DB = [("descontos","links de marketplace com desconto")] if DESCONTOS_ON else []
_DE = [("discounts","marketplace links with discounts")] if DESCONTOS_ON else []
OWNER_CHAT_ID = 7880647130  # chat da dona (recebe os /report)
COMMANDS_BR = [("start","começar")] + _DB + [("onsaronrona","notificações personalizadas"),
    ("onsinhaonline","minhas redes sociais e sites"),("tarot","tiragem de tarot"),("ururu","foto do ururu + meditação"),
    ("temis","foto da temis + vídeo"),("malu","foto da malu + tópico do reddit"),
    ("ratazano","limpeza espiritual de 21 dias"),("ofertas","melhores ofertas do dia"),("report","reportar bug ou enviar sugestão")]
COMMANDS_EN = [("start","start")] + _DE + [("onsapurr","personalized notifications"),
    ("socials","my social networks and sites"),("tarot","tarot reading"),("ururu","ururu photo + guided meditation"),
    ("temis","temis photo + youtube video"),("malu","malu photo + reddit topic"),
    ("ratazano","21-day spiritual cleanse"),("deals","best deals of the day"),("report","report a bug or send a suggestion")]
WELCOME_PHOTO = os.path.join(os.path.dirname(__file__), "media", "onsa_pantera.jpg")  # /start photo (her 47714948)

# CONTENT SLOTS - pending her (47808538). Fill file paths / text here when she sends them.
CONTENT = {
    "ururu_photo": None, "ururu_meditation": None,   # 47655658: photo of ururu + guided meditation
    "temis_photo": None, "temis_video": None,        # 47655658: photo of temis + YouTube suggestion
    "malu_photo": None, "malu_topic": None,          # 47657210/47657711: reddit topic + photo of malu
    "ratazano_text": None,                           # 47659650/47661152: 21-day spiritual cleanse
    "onsinhaonline_list": None,                      # 47653098: her social networks and sites
}

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

# Per-topic notification prefs (her 47843425): /topicos toggles which topics the person gets notified about.
TOPICS_BR = ["mercado","calçados","domésticos","farmácia","moda","pets","camping","carros","eletrônicos","viagens","unhas","makes","cosméticos","esotéricos","hobbies","serviços","livros","acessórios","esportes","grow","jardinagem"]
TOPICS_EN = ["groceries","shoes","home","pharmacy","fashion","pets","camping","cars","tech","travel","nails","makeup","cosmetics","esoteric","hobbies","services","books","accessories","sports","grow","gardening"]

class Bot:
    def __init__(self, handle, token_file):
        self.handle, self.lang = handle, HANDLES[handle]
        self.token = open(token_file).read().strip()
        self.api = f"https://api.telegram.org/bot{self.token}"
        self.offset_file = os.path.join(DATA_DIR, f"{handle}_offset.txt")
        self.subs_file = os.path.join(DATA_DIR, f"{handle}_subs.json")
        self.pending_file = os.path.join(DATA_DIR, f"{handle}_pending_desconto.json")
        os.makedirs(DATA_DIR, exist_ok=True)

    # ---- API ----
    def call(self, method, **params):
        data = urllib.parse.urlencode(params).encode()
        req = urllib.request.Request(f"{self.api}/{method}", data=data)
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())

    def send_photo(self, chat_id, path, caption=None, parse_mode=None):
        boundary = "----pybot"
        parts = []
        def field(name, value):
            parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode())
        field("chat_id", chat_id)
        if caption:
            field("caption", caption)
        if parse_mode:
            field("parse_mode", parse_mode)
        photo = open(path, "rb").read()
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"photo.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n".encode() + photo + b"\r\n")
        parts.append(f"--{boundary}--\r\n".encode())
        req = urllib.request.Request(f"{self.api}/sendPhoto", data=b"".join(parts),
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())

    # ---- state ----
    def entry(self, subs, chat):
        # normalize legacy plain-string subs (mode only) to dicts with keywords
        e = subs.get(str(chat))
        if not isinstance(e, dict):
            e = {"mode": e} if isinstance(e, str) else {}
            subs[str(chat)] = e
        return e

    def _load(self, path, default):
        try:
            return json.load(open(path))
        except Exception:
            return default

    def _save(self, path, obj):
        json.dump(obj, open(path, "w"))

    # ---- handlers ----
    def dispatch(self, msg):
        chat = msg["chat"]["id"]
        text = (msg.get("text") or "").strip()
        t = __import__("promo_agg.bot_texts", fromlist=["x"])
        L = "BR" if self.lang == "br" else "EN_DRAFT"
        txt = lambda key: getattr(t, f"{key}_{L}")
        if not text.startswith("/"):
            pending = self._load(self.pending_file, {})
            if str(chat) in pending and text:
                # /descontos aberto: qualquer texto (link, dominio ou nome da loja) recebe a resposta do /descontos
                del pending[str(chat)]
                self._save(self.pending_file, pending)
                self.reply_desconto(chat, text)
                return
            subs = self._load(self.subs_file, {})
            entry = subs.get(str(chat))
            if isinstance(entry, dict) and entry.get("awaiting_keyword") and text and not text.startswith("http"):
                entry.pop("awaiting_keyword", None)
                kws = entry.setdefault("keywords", [])
                kw = text.lower().strip()
                if kw not in kws:
                    kws.append(kw)
                self._save(self.subs_file, subs)
                self.call("sendMessage", chat_id=chat, text=txt("CUSTOMIZADO_OK").format(kw=kw), parse_mode="HTML")
                return
            if isinstance(entry, dict) and entry.get("awaiting_topic"):
                topics = TOPICS_BR if self.lang == "br" else TOPICS_EN
                valid = {t.lower() for t in topics}
                picked = [t.strip().lower() for t in text.split(",") if t.strip() and t.strip().lower() in valid]
                if any(t in ("todos", "all") for t in text.lower().split(",")):
                    picked = ["todos"]
                entry["topics"] = picked
                entry.pop("awaiting_topic", None)
                self._save(self.subs_file, subs)
                conf = ("anotado! vc vai receber notificação de: {topicos}".replace("{topicos}", ", ".join(picked) if picked else "nenhum tópico")) if self.lang == "br" else ("done! you'll get notifications for: " + (", ".join(picked) if picked else "no topics"))
                self.call("sendMessage", chat_id=chat, text=conf)
            return
        cmd = text.split()[0].split("@")[0].lower()
        if cmd == "/report" and not getattr(self, "group_mode", False):
            self.handle_report(msg, text)
            return
        # EN command names (PT aliases still accepted): /discounts /onsapurr /socials /custom /remove
        cmd = {"/discounts": "/descontos", "/onsapurr": "/onsaronrona", "/socials": "/onsinhaonline",
               "/custom": "/customizado", "/remove": "/tirar", "/1card": "/1carta", "/3cards": "/3cartas", "/7cards": "/7cartas", "/yesorno": "/simounao"}.get(cmd, cmd)
        arg = text[len(text.split()[0]):].strip()
        # qualquer comando novo fecha esperas abertas (palavra-chave do /custom, topicos, link do /descontos):
        # so o proprio /customizado, /topicos ou /descontos reabre a sua espera.
        subs0 = self._load(self.subs_file, {})
        e0 = subs0.get(str(chat))
        if isinstance(e0, dict) and cmd not in ("/customizado", "/topicos") and (e0.get("awaiting_keyword") or e0.get("awaiting_topic")):
            e0.pop("awaiting_keyword", None); e0.pop("awaiting_topic", None)
            self._save(self.subs_file, subs0)
        if cmd != "/descontos":
            pend0 = self._load(self.pending_file, {})
            if str(chat) in pend0:
                del pend0[str(chat)]
                self._save(self.pending_file, pend0)
        if cmd in ("/us", "/uk") and self.lang == "en":
            t = __import__("promo_agg.bot_texts", fromlist=["x"])
            subs = self._load(self.subs_file, {})
            self.entry(subs, chat)["region"] = cmd[1:].upper()
            self._save(self.subs_file, subs)
            e = self.entry(subs, chat)
            go = e.pop("after_region", None)
            self._save(self.subs_file, subs)
            self.call("sendMessage", chat_id=chat, text=t.REGION_SET_EN_DRAFT[cmd[1:].upper()])
            if True:  # menu sempre apos /us ou /uk, de onde vier (pedido 49582919)
                self.call("sendMessage", chat_id=chat, text=txt("ONSARONRONA_OPTIONS"), parse_mode="HTML")
            return
        if cmd == "/start":
            welcome = txt("WELCOME")
            if os.path.exists(WELCOME_PHOTO):
                # caption limit is 1024 chars; if the welcome text is longer, send photo then full text.
                # parse_mode=HTML for the <s>quase</s> strikethrough (her 47876260); texts contain no other <>&
                if len(welcome) <= 1024:
                    self.send_photo(chat, WELCOME_PHOTO, welcome, parse_mode="HTML")
                else:
                    self.send_photo(chat, WELCOME_PHOTO)
                    self.call("sendMessage", chat_id=chat, text=welcome, parse_mode="HTML")
            else:
                self.call("sendMessage", chat_id=chat, text=welcome, parse_mode="HTML")
        elif cmd == "/descontos" and not DESCONTOS_ON:
            pass  # desativado (pedido dela 51985417/51985891). Religar: env DESCONTOS_ON=1 no Render + redeploy
        elif cmd == "/descontos":
            if not os.environ.get("AFF_ENABLED", "").strip():
                self.call("sendMessage", chat_id=chat, text=txt("DESCONTOS_UNAVAILABLE"))
            elif arg:
                self.reply_desconto(chat, arg)
            else:
                pending = self._load(self.pending_file, {})
                pending[str(chat)] = True
                self._save(self.pending_file, pending)
                self.call("sendMessage", chat_id=chat, text=txt("DESCONTOS_PROMPT"))
        elif cmd == "/onsinhaonline":
            self.reply_content(chat, "onsinhaonline_list")
        elif cmd == "/ururu":
            self.reply_content(chat, "ururu_photo", "ururu_meditation")
        elif cmd == "/temis":
            self.reply_content(chat, "temis_photo", "temis_video")
        elif cmd == "/malu":
            self.reply_content(chat, "malu_photo", "malu_topic")
        elif cmd == "/ratazano":
            self.reply_content(chat, "ratazano_text")
        elif cmd == "/tarot":
            menu = txt("TAROT_MENU")
            if getattr(self, "group_mode", False):
                # em grupo o comando precisa do @bot (varios bots no grupo): /1carta -> /1carta@onsinhabot
                menu = "\n".join(l + "@" + self.handle if l.startswith("/") else l for l in menu.split("\n"))
            self.call("sendMessage", chat_id=chat, text=menu, parse_mode="HTML")
        elif cmd in ("/1carta", "/3cartas", "/7cartas", "/simounao"):
            from .tarot import draw, image_path
            n = {"/1carta": 1, "/3cartas": 3, "/7cartas": 7, "/simounao": 1}[cmd]
            for cid, dados in draw(n):
                # textos curtos originais por ora (48527983); legendas v5 ficam guardadas em tarot_resumos_v5_aguardando.json
                if self.lang == "br":
                    caption = f"{dados['nome_pt']}\n\n{dados['resumo_pt']}"
                else:
                    caption = f"{dados['nome_en']}\n\n{dados['resumo_en']}"
                extra = None
                if cmd == "/simounao":
                    base = ({"sim": "SIM ✨", "não": "NÃO 🌑", "talvez": "TALVEZ 🌗"} if self.lang == "br" else {"sim": "YES ✨", "não": "NO 🌑", "talvez": "MAYBE 🌗"}).get(dados.get("sim_nao"), "")
                    if dados.get("sim_nao_forca") == "forte" and base:
                        base = base.replace(" ✨", "! ✨").replace(" 🌑", "! 🌑").replace(" 🌗", "! 🌗")
                    texto = (dados.get("sim_nao_texto_en") if self.lang == "en" else dados.get("sim_nao_texto")) or ""
                    linha = (f"a resposta: {base}" if self.lang == "br" else f"the answer: {base}")
                    if texto:
                        linha += f"\n{texto}"
                    if len(caption) + len(linha) + 2 <= 1024:
                        caption += "\n\n" + linha
                    else:
                        extra = linha
                path = image_path(dados)
                if path:
                    self.send_photo(chat, path, caption)
                else:
                    self.call("sendMessage", chat_id=chat, text=caption)
                if extra:
                    self.call("sendMessage", chat_id=chat, text=extra)
        elif cmd == "/topicos":
            subs = self._load(self.subs_file, {})
            prefs = subs.get(str(chat), {}).get("topics") if isinstance(subs.get(str(chat)), dict) else None
            topics = TOPICS_BR if self.lang == "br" else TOPICS_EN
            if not arg:
                subs.setdefault(str(chat), {})["awaiting_topic"] = True
                self._save(self.subs_file, subs)
                chosen = ", ".join(prefs) if prefs else ("nenhum" if self.lang == "br" else "none")
                msg = ("escolhe os tópicos que vc quer receber notificação, separados por vírgula (ou 'todos' pra receber de todos). agora tu tá com: {atual}".replace("{atual}", chosen) + "\n\n" + ", ".join(topics)) if self.lang == "br" else ("pick the topics you want notifications for, comma-separated (or 'all' for every topic). right now you have: " + chosen + "\n\n" + ", ".join(topics))
                self.call("sendMessage", chat_id=chat, text=msg)
            else:
                picked = [t.strip().lower() for t in arg.split(",") if t.strip()]
                valid = {t.lower() for t in topics}
                if any(t in ("todos", "all") for t in picked):
                    picked = ["todos"]
                else:
                    picked = [t for t in picked if t in valid]
                entry = subs.setdefault(str(chat), {})
                entry["topics"] = picked
                entry.pop("awaiting_topic", None)
                self._save(self.subs_file, subs)
                conf = ("anotado! vc vai receber notificação de: {topicos}".replace("{topicos}", ", ".join(picked) if picked else "nenhum tópico")) if self.lang == "br" else ("done! you'll get notifications for: " + (", ".join(picked) if picked else "no topics"))
                self.call("sendMessage", chat_id=chat, text=conf)
        elif cmd == "/customizado":
            subs = self._load(self.subs_file, {})
            self.entry(subs, chat)["awaiting_keyword"] = True
            self._save(self.subs_file, subs)
            self.call("sendMessage", chat_id=chat, text=txt("CUSTOMIZADO_ASK"))
        elif cmd == "/tirar":
            subs = self._load(self.subs_file, {})
            e = self.entry(subs, chat)
            kws = e.get("keywords", [])
            kw = arg.lower().strip()
            if kw and kw in kws:
                kws.remove(kw)
                self._save(self.subs_file, subs)
                self.call("sendMessage", chat_id=chat, text=txt("CUSTOMIZADO_REMOVED").format(kw=kw), parse_mode="HTML")
            else:
                self.call("sendMessage", chat_id=chat, text=txt("CUSTOMIZADO_NONE"))
        elif cmd in ("/ofertas", "/deals"):
            subs = self._load(self.subs_file, {})
            e = self.entry(subs, chat)
            e["ofertas"] = not e.get("ofertas")
            self._save(self.subs_file, subs)
            on = e["ofertas"]
            if self.lang == "br":
                m = "pronto, vc vai receber as <b>melhores ofertas do dia</b>, sem limite 🐆\n(manda /ofertas de novo pra desligar)" if on else "ok, desliguei as <b>melhores ofertas do dia</b>"
            else:
                m = "done, you'll get the <b>best deals of the day</b>, no limit 🐆\n(send /deals again to turn it off)" if on else "ok, <b>best deals of the day</b> are off"
            self.call("sendMessage", chat_id=chat, text=m, parse_mode="HTML")
            if on:
                self.ask_region_if_needed(chat)
        elif cmd == "/onsaronrona" or cmd in ("/single", "/regular", "/all", "/recap"):
            sub = cmd[1:] if cmd != "/onsaronrona" else arg.lower()
            replies = txt("ONSARONRONA_REPLY")
            if sub in replies:
                subs = self._load(self.subs_file, {})
                self.entry(subs, chat)["mode"] = sub
                self._save(self.subs_file, subs)
                self.call("sendMessage", chat_id=chat, text=replies[sub], parse_mode="HTML")
                self.ask_region_if_needed(chat)
            else:
                if self.lang == "en":
                    # EN: /onsapurr sempre pergunta a regiao primeiro (pedido 49546402); o menu vem depois do /us ou /uk
                    subs = self._load(self.subs_file, {})
                    self.entry(subs, chat)["after_region"] = True
                    self._save(self.subs_file, subs)
                    t = __import__("promo_agg.bot_texts", fromlist=["x"])
                    self.call("sendMessage", chat_id=chat, text=t.REGION_ASK_EN_DRAFT)
                else:
                    self.call("sendMessage", chat_id=chat, text=txt("ONSARONRONA_OPTIONS"), parse_mode="HTML")

    def ask_region_if_needed(self, chat):
        if self.lang != "en":
            return
        subs = self._load(self.subs_file, {})
        if self.entry(subs, chat).get("region"):
            return
        t = __import__("promo_agg.bot_texts", fromlist=["x"])
        self.call("sendMessage", chat_id=chat, text=t.REGION_ASK_EN_DRAFT)

    def reply_content(self, chat, *keys):
        t = __import__("promo_agg.bot_texts", fromlist=["x"])
        L = "BR" if self.lang == "br" else "EN_DRAFT"
        if any(CONTENT.get(k) for k in keys):
            for k in keys:
                v = CONTENT.get(k)
                if not v:
                    continue
                if k.endswith("_photo") and os.path.exists(v):
                    self.send_photo(chat, v)
                else:
                    self.call("sendMessage", chat_id=chat, text=v)
        else:
            self.call("sendMessage", chat_id=chat, text=getattr(t, f"PLACEHOLDER_REPLY_{L}"))

    # /descontos: link de afiliado SEMPRE que o marketplace estiver ligado (flag AFF_ENABLED=amazon,shopee,...
    # + credencial do marketplace). Quem ainda nao esta ligado responde "em breve". Ver bot_texts DESCONTOS_*.
    AFF_STORES = {"amazon": ("amazon", "amazon_us", "amazon_uk"), "shopee": ("shopee",), "aliexpress": ("aliexpress",),
                  "mercadolivre": ("mercadolivre",), "shein": ("shein",), "etsy": ("etsy",)}

    def reply_desconto(self, chat, url):
        t = __import__("promo_agg.bot_texts", fromlist=["x"])
        L = "BR" if self.lang == "br" else "EN_DRAFT"
        from .converter import ShopeeAPIConverter, AliExpressConverter, AmazonAssociatesConverter, StoreRouterConverter, ConverterUnavailable
        from .detector import detect_store
        if not url.startswith("http") and " " not in url.strip() and "." in url:
            url = "https://" + url.strip()
        store = detect_store(url)
        enabled = {x.strip() for x in os.environ.get("AFF_ENABLED", "").split(",") if x.strip()}
        on = lambda key: any(store in keys for name, keys in self.AFF_STORES.items() if name in enabled and key == name)
        mapping = {"shopee": ShopeeAPIConverter(os.environ.get("SHOPEE_APP_ID"), os.environ.get("SHOPEE_SECRET")),
                   "aliexpress": AliExpressConverter(os.environ.get("ALIEXPRESS_APP_KEY"), os.environ.get("ALIEXPRESS_SECRET")),
                   "amazon": AmazonAssociatesConverter("br", os.environ.get("AMAZON_TAG_BR", "maitww065-20")),
                   "amazon_us": AmazonAssociatesConverter("us", os.environ.get("AMAZON_TAG_US")),
                   "amazon_uk": AmazonAssociatesConverter("uk", os.environ.get("AMAZON_TAG_UK"))}
        link = None
        if store and any(on(n) for n in self.AFF_STORES):
            try:
                link = StoreRouterConverter(mapping).convert(store, url)
            except (ConverterUnavailable, NotImplementedError):
                link = None
        if link:
            # nenhum conversor atual aplica desconto de verdade (so o link de afiliado): frase "sem desconto"
            self.call("sendMessage", chat_id=chat, text=link + "\n\n" + getattr(t, f"DESCONTOS_LINK_SEM_DESCONTO_{L}"), disable_web_page_preview="true")
        else:
            self.call("sendMessage", chat_id=chat, text=getattr(t, f"DESCONTOS_UNAVAILABLE_{L}"))

    def handle_report(self, msg, text):
        """/report <bug>: guarda em data/reports.json (espelhado na branch state, sem identidade) e avisa a dona no privado."""
        import hashlib
        chat = msg["chat"]["id"]
        body = text.split(None, 1)[1].strip() if len(text.split(None, 1)) > 1 else ""
        br = self.lang == "br"
        if not body:
            self.call("sendMessage", chat_id=chat, text=("escreve o bug ou a sugestão junto do comando, tipo: /report o /tarot não respondeu" if br else "write your bug or suggestion after the command, like: /report /tarot did not answer"))
            return
        body = body[:1500]
        rid = int(time.time())
        who = hashlib.sha256(f"{self.handle}:{chat}".encode()).hexdigest()[:8]
        reports = self._load(os.path.join(DATA_DIR, "reports.json"), [])
        reports.append({"id": rid, "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "bot": self.handle, "user": who, "text": body})
        self._save(os.path.join(DATA_DIR, "reports.json"), reports)
        frm = msg.get("from", {})
        uname = ("@" + frm["username"]) if frm.get("username") else (frm.get("first_name") or "?")
        try:
            self.call("sendMessage", chat_id=OWNER_CHAT_ID, text=f"report (bug/sugestão) {self.handle} #{rid} de {uname} (user {who}):\n{body}")
        except Exception as e:
            print("report notify error:", e, flush=True)
        self.call("sendMessage", chat_id=chat, text=("recebi, obrigada! 🐆" if br else "got your report, thanks! 🐆"))

    def run(self):
        try:
            self.offset = int(open(self.offset_file).read().strip())
        except Exception:
            self.offset = 0
        cmds = COMMANDS_BR if self.lang == "br" else COMMANDS_EN
        try:
            r = self.call("setMyCommands", commands=json.dumps([{"command": c, "description": "\u200b" + d} for c, d in cmds]))
            print(f"{self.handle} setMyCommands: {r.get('ok')}", flush=True)
        except Exception as e:
            print("setMyCommands error:", e, flush=True)
        print(f"{self.handle} polling from offset {self.offset}", flush=True)
        while True:
            try:
                r = self.call("getUpdates", offset=self.offset, timeout=30, allowed_updates='["message"]')
                for upd in r.get("result", []):
                    self.offset = upd["update_id"] + 1
                    self._save(self.offset_file, self.offset)
                    msg = upd.get("message")
                    if msg and msg.get("chat", {}).get("type") == "private":
                        try:
                            self.dispatch(msg)
                        except Exception as e:
                            print("handler error:", e, flush=True)
            except Exception as e:
                print("poll error:", e, flush=True)
                time.sleep(5)

if __name__ == "__main__":
    handle = sys.argv[1]
    token_file = sys.argv[2] if len(sys.argv) > 2 else os.environ["BOT_TOKEN_FILE"]
    Bot(handle, token_file).run()
