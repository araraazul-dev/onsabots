"""Detect promo posts in source-group messages and extract fields."""
import re
from .models import Promo, SourceMessage
from .categories import REGISTRY, DEFAULT_KEY
from . import regions

URL_RE = re.compile(r"https?://[^\s)>\]]+", re.I)
COUPON_RE = re.compile(r"(?:cupom|c[oó]digo|coupon|code)\s*[:\-]?\s*([A-Z0-9]{4,20})", re.I)
PCT_RE = re.compile(r"(\d{1,2})\s*%")
PROMO_WORDS = re.compile(r"(promo|deal|sale|coupon|code|oferta|desconto|cupom|menor pre[cç]o|queda|imperd|off|liquida)", re.I)


def classify(text):
    t = text.lower()
    scores = {k: sum(bool(re.search(r"\b" + re.escape(w), t)) for w in c.keywords) for k, c in REGISTRY.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else DEFAULT_KEY

def detect_store(url, region=None):
    return regions.store_for_url(url, region)[1]

def detect(msg: SourceMessage, region=None):
    """Return Promo or None. Requires a supported-store URL and promo signals."""
    urls = msg.urls or URL_RE.findall(msg.text)
    for u in urls:
        rk, store = regions.store_for_url(u, region)
        if not store:
            continue
        R = regions.get(rk)
        price_re = re.compile(R.price_regex, re.I)
        if not (PROMO_WORDS.search(msg.text) or price_re.search(msg.text)):
            return None
        prices = [R.parse_number(p) for p in price_re.findall(msg.text)]
        price = min(prices) if prices else None
        old = max(prices) if len(prices) > 1 else None
        m = COUPON_RE.search(msg.text)
        pct = PCT_RE.search(msg.text)
        first = next((l.strip() for l in msg.text.splitlines()
                      if l.strip() and not URL_RE.search(l)), "")
        title = re.sub(r"\b(OFERTA|PROMO|PROMOÇÃO|IMPERDÍVEL|DEAL|SALE)\b", "", re.sub(r"[^\w\s%,.\-/À-ÿ]", "", first), flags=re.I).strip()[:90]
        return Promo(msg.group, msg.message_id, store, u, title, price, old,
                     m.group(1).upper() if m else None, classify(msg.text),
                     int(pct.group(1)) if pct else (round((1 - price / old) * 100) if old and price else None), rk)
    return None
