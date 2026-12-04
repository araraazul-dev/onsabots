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
import json, os, re, threading, time, unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo

HER_ID = 5072451765
_LOCK = threading.RLock()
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
                  "deal_emojis": ["\u2764\u200d\U0001F525", "\u2764\ufe0f\u200d\U0001F525"],  # reacao dela nas principais promocoes (58268475/58269125); com e sem FE0F
                  "deal_min_discount_pct": 30,     # desconto > 30% sobre o valor do comercio local (58432306)
                  "deal_bot_react": True,          # bot marca o post com o emoji de oferta (58421: "as melhores ofertas marcadas")
                  "deal_min_price": 10,            # so produto com PRECO acima de 10 (58280567, leitura literal; sem moeda: R$/$/£ pelo numero)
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
    ents = msg.get("entities") if msg.get("text") else msg.get("caption_entities")
    bold = [text[e["offset"]:e["offset"] + e["length"]] for e in (ents or []) if e.get("type") == "bold"]
    strike = [text[e["offset"]:e["offset"] + e["length"]] for e in (ents or []) if e.get("type") == "strikethrough"]
    tid = msg.get("message_thread_id") if msg.get("is_topic_message") else None
    cid = str(chat["id"])[4:]  # -100xxxx -> xxxx
    link = f"https://t.me/c/{cid}/{tid}/{msg['message_id']}" if tid else f"https://t.me/c/{cid}/{msg['message_id']}"
    return {"region": region, "tz": tz, "text": text, "topic": topic_key(region, tid) if tid else None,
            "link": link, "media_group": msg.get("media_group_id"), "chat": chat["id"], "mid": msg["message_id"], "bold": bold, "strike": strike}

def synthetic_post(d):
    """Payload do /post-hook -> msg no formato do Telegram, como se fosse post dela (so entra no motor se o chat e vigiado)."""
    try:
        chat_id, mid = int(d["chat_id"]), int(d["message_id"])
    except (KeyError, TypeError, ValueError):
        return None
    msg = {"message_id": mid, "chat": {"id": chat_id, "type": "supergroup"}, "from": {"id": HER_ID}}
    key = "text" if d.get("text") else "caption"
    msg[key] = d.get("text") or d.get("caption") or ""
    if not msg[key]:
        msg["photo"] = [{}]
    msg["entities" if key == "text" else "caption_entities"] = d.get("entities") or []
    if d.get("message_thread_id"):
        msg["message_thread_id"], msg["is_topic_message"] = int(d["message_thread_id"]), True
    if d.get("media_group_id"):
        msg["media_group_id"] = str(d["media_group_id"])
    return msg

def handle_hook_post(bot, msg):
    """Hook de publicacao: igual a um post dela, mas ignora repeticao do mesmo (chat, message_id) para nao reenviar."""
    key = f"{msg['chat']['id']}:{msg['message_id']}"
    with _LOCK:
        state = _load(STATE_FILE, {"counts": {}, "albums": {}})
        seen = state.setdefault("hook_seen", {})
        if key in seen:
            return False
        seen[key] = time.time()
        state["hook_seen"] = {k: v for k, v in seen.items() if time.time() - v < 7 * 86400}
        _save(STATE_FILE, state)
    handle_group_post(bot, msg)
    return True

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

def deliver(bot, uid, post):
    """Copia o post do grupo pra DM (copyMessage / copyMessages p/ album, sem mostrar origem). Se falhar, manda texto+link."""
    mids = post.get("mids") or ([post["mid"]] if post.get("mid") else [])
    if post.get("chat") and mids:
        try:
            if len(mids) > 1:
                bot.call("copyMessages", chat_id=int(uid), from_chat_id=post["chat"], message_ids=json.dumps(sorted(mids)))
            else:
                bot.call("copyMessage", chat_id=int(uid), from_chat_id=post["chat"], message_id=mids[0])
            return True, ""
        except Exception as e:
            err = f" (copia falhou: {e})"
    else:
        err = " (sem ids pra copiar)"
    try:
        bot.call("sendMessage", chat_id=int(uid), text=message_text(bot.lang, post), disable_web_page_preview="true")
        return True, err
    except Exception as e:
        return False, err + f" (envio falhou: {e})"

def handle_group_post(bot, msg):
    info = post_info(bot.handle, msg)
    if not info:
        return
    with _LOCK:
        state = _load(STATE_FILE, {"counts": {}, "albums": {}})
        first_of_album = True
        if info["media_group"]:
            first_of_album = info["media_group"] not in state.setdefault("albums", {})
            state["albums"][info["media_group"]] = time.time()
            state["albums"] = {k: v for k, v in state["albums"].items() if time.time() - v < 86400}
            ag = state.setdefault("album_ids", {}).setdefault(f"{info['chat']}:{info['media_group']}", [])
            if info["mid"] not in ag:
                ag.append(info["mid"])
        posts = state.setdefault("posts", {})  # cache pra reacao (o update de reacao nao traz o texto)
        posts[f"{info['chat']}:{info['mid']}"] = {k: info[k] for k in ("region", "tz", "text", "topic", "link", "chat", "mid", "bold", "strike")}
        if info["media_group"]:
            posts[f"{info['chat']}:{info['mid']}"]["media_group"] = info["media_group"]
        for k in sorted(posts, key=lambda x: int(x.split(":")[1]))[:-300]:
            posts.pop(k, None)
        _save(STATE_FILE, state)
    if not first_of_album:  # album = 1 notificacao so
        return
    if info["media_group"]:  # espera o resto do album chegar pra copiar todos
        threading.Timer(4.0, _notify_post, args=(bot, info)).start()
    else:
        _notify_post(bot, info)

def _album_mids(state, chat, media_group, fallback_mid):
    ids = state.get("album_ids", {}).get(f"{chat}:{media_group}") if media_group else None
    return sorted(ids) if ids else [fallback_mid]

def _notify_post(bot, info):
  try:
   with _LOCK:
    state = _load(STATE_FILE, {"counts": {}, "albums": {}})
    info["mids"] = _album_mids(state, info["chat"], info["media_group"], info["mid"])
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
            delivered, extra = deliver(bot, uid, info)
            why += extra
        log.append({"t": datetime.utcnow().isoformat(timespec="seconds"), "bot": bot.handle, "user": uid,
                    "motivo": why, "entregue": delivered, "live": live, "post": info["link"]})
    try:
        _auto_deal(bot, info, state, log)
    except Exception as e:
        print("auto_deal error:", e, flush=True)
    _save(STATE_FILE, state)
    _save(LOG_FILE, log[-500:])
  except Exception as e:
    print("notify_post error:", e, flush=True)



_PRICE_RE = re.compile(r"(?:r\$|\$|£|us\$)\s*(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)", re.I)

def _to_float(raw):
    raw = raw.strip()
    m = re.search(r"[.,](\d{1,2})$", raw)
    if m:
        whole = re.sub(r"[.,]", "", raw[:m.start()])
        return float(f"{whole or 0}.{m.group(1)}")
    return float(re.sub(r"[.,]", "", raw))

def extract_price(text):
    """Preco do produto = menor valor monetario do post (de R$X por R$Y -> Y). None se nao achar nenhum."""
    vals = []
    for raw in _PRICE_RE.findall(text or ""):
        try:
            vals.append(_to_float(raw))
        except ValueError:
            pass
    vals = [v for v in vals if v > 0]
    return min(vals) if vals else None

def discount_pct(text):
    """% de desconto = (maior - menor) / maior entre os valores do post ('de X por Y'); None se so houver 1 valor."""
    vals = []
    for raw in _PRICE_RE.findall(text or ""):
        try:
            vals.append(_to_float(raw))
        except ValueError:
            pass
    vals = [v for v in vals if v > 0]
    if len(vals) < 2 or max(vals) == min(vals):
        return None
    return (max(vals) - min(vals)) / max(vals) * 100

def _vals(text):
    out = []
    for raw in _PRICE_RE.findall(text or ""):
        try:
            out.append(_to_float(raw))
        except ValueError:
            pass
    return [v for v in out if v > 0]

def is_top_deal(cfg, post):
    """Post certo p/ /hot (58432306): preco do produto > deal_min_price E desconto > deal_min_discount_pct sobre o valor de
    comparacao do comercio local. Valor de comparacao = o que esta TACHADO no post (strikethrough); sem tachado, o maior valor do texto.
    Preco do produto = menor valor nao tachado (sem tachado: o menor do texto)."""
    allv = _vals(post.get("text"))
    struck = [v for t in post.get("strike") or [] for v in _vals(t)]
    if not allv:
        return False, "sem preco no texto"
    ref = max(struck) if struck else max(allv)
    rest = list(allv)
    for v in struck:
        if v in rest:
            rest.remove(v)
    price = min(rest) if rest else None
    if price is None or price <= cfg["deal_min_price"]:
        return False, f"preco {price} nao passa de {cfg['deal_min_price']}"
    if ref <= price:
        return False, "sem valor de comparacao maior que o preco"
    pct = (ref - price) / ref * 100
    if pct > cfg["deal_min_discount_pct"]:
        return True, f"desconto {pct:.0f}% sobre {ref}, preco {price}"
    return False, f"desconto {pct:.0f}% nao passa de {cfg['deal_min_discount_pct']}%"

def _send_deal(bot, cfg, state, post, key, log, why):
    """Entrega aos assinantes /hot (mode 'hot'), sem limite diario. Dedup por post (deal_marked), compartilhado entre
    reacao dela e disparo automatico: nunca envia 2x o mesmo post."""
    dealt = state.setdefault("deal_marked", {})
    if key in dealt:
        return False
    dealt[key] = time.time()
    state["deal_marked"] = {k: v for k, v in dealt.items() if time.time() - v < 7 * 86400}
    live = os.environ.get("NOTIFY_LIVE") == "1"
    for u, entry in _load(bot.subs_file, {}).items():
        if not isinstance(entry, dict) or entry.get("mode") != "hot":
            continue
        user_region = "BR" if bot.handle == "onsinhabot" else (entry.get("region") or "").upper()
        if user_region != post["region"]:
            continue
        delivered, extra = False, ""
        if live or int(u) in cfg.get("test_recipients", [HER_ID, 7880647130]):
            delivered, extra = deliver(bot, u, post)
        log.append({"t": datetime.utcnow().isoformat(timespec="seconds"), "bot": bot.handle, "user": u,
                    "motivo": f"oferta do dia ({why})" + extra, "entregue": delivered, "live": live, "post": post["link"]})
    return True

def _auto_deal(bot, info, state, log):
    cfg = config()
    cfg.update((cfg.get("deal_by_bot") or {}).get(bot.handle, {}))   # override por bot em data/notify_config.json: {"deal_by_bot": {"onsinhasbot": {"deal_min_price": 10, "deal_min_discount_pct": 30}}}
    ok, why = is_top_deal(cfg, info)
    stamp = datetime.utcnow().isoformat(timespec="seconds")
    if not ok:
        log.append({"t": stamp, "bot": bot.handle, "motivo": "oferta automatica ignorada: " + why, "post": info["link"]})
        return
    key = f"{info['chat']}:{info['mid']}"
    if _send_deal(bot, cfg, state, info, key, log, "auto: " + why) and cfg.get("deal_bot_react"):
        try:
            bot.call("setMessageReaction", chat_id=info["chat"], message_id=info["mid"],
                     reaction=json.dumps([{"type": "emoji", "emoji": cfg["deal_emojis"][0]}]))
        except Exception as e:
            log.append({"t": stamp, "bot": bot.handle, "motivo": f"bot nao conseguiu reagir: {e}", "post": info["link"]})


def is_deal_reaction(cfg, rx):
    emojis = lambda lst: {r.get("emoji") for r in lst or [] if r.get("type") == "emoji"}
    deal = set(cfg["deal_emojis"])
    return bool(emojis(rx.get("new_reaction")) & deal) and not (emojis(rx.get("old_reaction")) & deal)

def handle_reaction(bot, rx):
    """update message_reaction: reacao autorizada com o emoji marcador num post vigiado -> DM aos assinantes 'regular'.
    Fonte: user = quem reagiu (ausente se anonimo, entao actor_chat); doc oficial MessageReactionUpdated."""
    cfg = config()
    cfg.update((cfg.get("deal_by_bot") or {}).get(bot.handle, {}))
    chat_id = (rx.get("chat") or {}).get("id")
    if chat_id not in WATCH.get(bot.handle, {}):
        return
    uid = (rx.get("user") or {}).get("id")
    if uid not in cfg["authorized_reactors"]:   # anonimo (actor_chat) ou outra pessoa: ignora
        return
    emojis = lambda lst: {r.get("emoji") for r in lst or [] if r.get("type") == "emoji"}
    if is_deal_reaction(cfg, rx):
        with _LOCK:
            _handle_deal_locked(bot, rx, cfg, chat_id)
    if cfg["reaction_emoji"] not in emojis(rx.get("new_reaction")) or cfg["reaction_emoji"] in emojis(rx.get("old_reaction")):
        return
    with _LOCK:
        _handle_reaction_locked(bot, rx, cfg, chat_id)

def _handle_deal_locked(bot, rx, cfg, chat_id):
    """Reacao DELA (deal_emojis) numa promocao -> mesma entrega do /hot, so se preco > deal_min_price. Nao mexe na regra 3-5 do 🔥."""
    state = _load(STATE_FILE, {"counts": {}, "albums": {}})
    key = f"{chat_id}:{rx['message_id']}"
    log = _load(LOG_FILE, [])
    stamp = lambda: datetime.utcnow().isoformat(timespec="seconds")
    post = state.get("posts", {}).get(key)
    if not post:
        log.append({"t": stamp(), "bot": bot.handle, "motivo": "oferta: post nao visto pelo bot (sem texto/preco), ignorado", "post": key})
        _save(LOG_FILE, log[-500:]); return
    price = extract_price(post.get("text"))
    if price is None or price <= cfg["deal_min_price"]:
        log.append({"t": stamp(), "bot": bot.handle, "motivo": f"oferta ignorada: preco {price} nao passa de {cfg['deal_min_price']}", "post": post["link"]})
        _save(LOG_FILE, log[-500:]); return
    post = dict(post, mids=_album_mids(state, chat_id, post.get("media_group"), rx["message_id"]))
    _send_deal(bot, cfg, state, post, key, log, f"reacao dela, preco {price}")
    _save(STATE_FILE, state)
    _save(LOG_FILE, log[-500:])

def _handle_reaction_locked(bot, rx, cfg, chat_id):
    state = _load(STATE_FILE, {"counts": {}, "albums": {}})
    key = f"{chat_id}:{rx['message_id']}"
    post = state.get("posts", {}).get(key)
    if post:
        post = dict(post, mids=_album_mids(state, chat_id, post.get("media_group"), rx["message_id"]))
    log = _load(LOG_FILE, [])
    if not post:  # post anterior ao boot: sem texto/topico, notifica so com o link (sem efeito colateral no grupo)
        region, tz = WATCH[bot.handle][chat_id]
        cid = str(chat_id)[4:]
        post = {"region": region, "tz": tz, "text": "", "topic": None, "link": f"https://t.me/c/{cid}/{rx['message_id']}", "chat": chat_id, "mid": rx["message_id"], "mids": [rx["message_id"]]}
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
        delivered, extra = False, ""
        if live or int(u) in cfg.get("test_recipients", [HER_ID, 7880647130]):
            delivered, extra = deliver(bot, u, post)
        log.append({"t": datetime.utcnow().isoformat(timespec="seconds"), "bot": bot.handle, "user": u,
                    "motivo": "regular (reacao)" + extra, "entregue": delivered, "live": live, "post": post["link"]})
    _save(STATE_FILE, state)
    _save(LOG_FILE, log[-500:])
