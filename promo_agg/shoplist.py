"""Recurring shopping lists (mercado, cosmeticos, farmacia): per-topic list of recurring items, price tracker,
and a periodic 'savings' post. Dry-run only; price source is a stub until a permitted source is decided.
Post logic (her audio 47551831/47552022): X = sum of the list items at the BASELINE store price (mercado: Zaffari),
Zaffari side = FULL shelf price (list price, WITHOUT their promotions; the baseline source must return that).
Y = sum of the same items at the BEST price (lowest) published in the group in the last 15 days (not the price of the
post day). Savings = X - Y. Only items that were actually published in the window AND have a baseline price count;
nothing is invented. No post when savings <= 0."""
import json, os, time
from dataclasses import dataclass, field, asdict
from html import escape
from typing import Optional
from .converter import ConverterUnavailable
from .formatter import title_case, footer_for, cat_emoji
from .pricewatch import PriceSource, StubPriceSource
from . import regions

PERIOD_DAYS = 15                      # her choice: every 15 days (she first said weekly); adjustable
LIST_TOPICS = ("mercado", "cosmeticos", "farmacia")   # topics with a list
DAY = 86400
# Baseline store per region/category. BR (her rule): mercado vs Zaffari (Porto Alegre), farmacia vs Panvel, cosmeticos vs Panvel then Belshop.
BASELINE_BY_REGION = {
    "br": {"mercado": "zaffari", "farmacia": "panvel", "cosmeticos": "panvel+belshop"},
    # US (confirmed by her 47601678): everything vs Target; cosmeticos falls back to Sephora when the item is not at Target (her 47603392)
    "us": {"mercado": "target", "farmacia": "target", "cosmeticos": "target+sephora"},
    # UK (confirmed by her 47603750): mercado vs Sainsbury's, farmacia vs Boots then Superdrug, cosmeticos vs Boots then Sephora (her 47603392: Sephora when not at the pharmacy)
    "uk": {"mercado": "sainsburys", "farmacia": "boots+superdrug", "cosmeticos": "boots+sephora"},
}
DEFAULT_BASELINE = BASELINE_BY_REGION["br"]   # BR default, kept for BR callers

@dataclass
class ListItem:
    name: str
    product_url: str = ""             # affiliate-eligible product page (store of the list); set when chosen
    baseline_urls: dict = field(default_factory=dict)   # multi-store baselines {store: url}, e.g. cosmeticos {"panvel": .., "belshop": ..}
    baseline_url: str = ""            # SAME product/size at the baseline store (e.g. Zaffari); required when the list has a baseline_store
    qty: int = 1
    keywords: list = field(default_factory=list)   # ALL must appear in a published offer title to count as this item (match is conservative)
    reference_price: Optional[float] = None   # price at start of period (set by the tracker, not by hand)
    last_price: Optional[float] = None
    history: list = field(default_factory=list)

@dataclass
class ShopList:
    category: str                     # mercado | cosmeticos | farmacia
    store: str = "amazon"             # list is per store (her example: Amazon)
    region: str = "br"
    baseline_store: Optional[str] = None   # None: baseline = our own price at start of period. "zaffari": baseline = that store's price
    period_days: int = PERIOD_DAYS
    items: list = field(default_factory=list)
    recaps: list = field(default_factory=list)   # [{ts, X, Y}] of each posted quinzenal recap (feeds trimestral/semestral/anual)
    period_start: Optional[float] = None
    last_post_at: Optional[float] = None

class ShopLists:
    def __init__(self, source: PriceSource = None, path="shoplists.json", baseline_source: PriceSource = None):
        self.source, self.path = source or StubPriceSource(), path
        self.baseline_source = baseline_source or StubPriceSource()   # Zaffari etc.: permitted source TBD
        self.lists = []
        if os.path.exists(path):
            for d in json.load(open(path)):
                items = [ListItem(**i) for i in d.pop("items")]
                self.lists.append(ShopList(items=items, **d))

    def save(self):
        json.dump([asdict(l) for l in self.lists], open(self.path, "w"), ensure_ascii=False)

    def get(self, category, region="br", store="amazon"):
        for l in self.lists:
            if (l.category, l.region, l.store) == (category, region, store): return l
        if category not in LIST_TOPICS: raise ValueError(f"no list for topic {category}")
        l = ShopList(category, store, region, baseline_store=BASELINE_BY_REGION.get(region, {}).get(category)); self.lists.append(l); return l

    def add_item(self, category, name, product_url="", qty=1, region="br", store="amazon", baseline_url="", keywords=None, baseline_urls=None):
        l = self.get(category, region, store)
        if not any(i.name.lower() == name.lower() for i in l.items):
            l.items.append(ListItem(name=name, product_url=product_url, qty=qty, keywords=list(keywords or name.lower().split()), baseline_url=baseline_url, baseline_urls=dict(baseline_urls or {}))); self.save()

    @staticmethod
    def _full(q):
        """Baseline stores often show a promo price. ALWAYS use the FULL (list) price (her rule 47572487, repeated): a source may
        return a number (taken as already full) or a dict {"price": promo, "list_price": full}; the list price wins. A promo-only
        dict (no list_price) is treated as unknown: no savings claimed for that item."""
        if isinstance(q, dict):
            return q.get("list_price")
        return q

    def track(self, now=None):
        """Read current prices. First price seen becomes the period reference."""
        now = time.time() if now is None else now
        for l in self.lists:
            for it in l.items:
                if not l.baseline_store:
                    try:
                        price = self.source.get_price(l.store, it.product_url)
                    except ConverterUnavailable:
                        return False          # no source: stop quietly
                    it.history.append((now, price)); it.last_price = price
                if l.baseline_store:
                    # reference = full price at the FIRST store in the hierarchy that has the item ("panvel+belshop": Panvel, then Belshop; not the cheapest)
                    urls = dict(it.baseline_urls) or ({l.baseline_store: it.baseline_url} if it.baseline_url else {})
                    ref = None
                    for st in l.baseline_store.split("+"):      # hierarchy, in order: panvel first, belshop ONLY if panvel lacks the item
                        if st not in urls: continue
                        try: ref = self._full(self.baseline_source.get_price(st, urls[st]))
                        except ConverterUnavailable: ref = None
                        if ref is not None: break
                    it.reference_price = ref   # none: no comparable baseline, no savings claimed
                    continue
                elif it.reference_price is None: it.reference_price = price
            if l.period_start is None: l.period_start = now
        self.save(); return True

    def due(self, l, now=None):
        now = time.time() if now is None else now
        return l.period_start is not None and now - l.period_start >= l.period_days * DAY

    def best_published(self, l, log, now=None):
        """{item: lowest price published in the window for that item}, any store (Amazon, ML, Shopee...). One entry per product:
        a product posted 5 times counts once, at its lowest posted price."""
        now = time.time() if now is None else now; lo = now - l.period_days * DAY; best = {}
        for e in log.entries:
            if e["category"] != l.category or e["region"] != l.region or e["ts"] < lo or e["ts"] > now: continue
            t = e["title"].lower()
            for it in l.items:
                if it.keywords and all(k in t for k in it.keywords):
                    if it.name not in best or e["price"] < best[it.name][0]: best[it.name] = (e["price"], e["ts"])
        return best

    def savings(self, l, log, now=None):
        """(X, Y, saving, rows[(item, base, best)]) over items published in the window with a baseline price."""
        best = self.best_published(l, log, now)
        rows = [(i, i.reference_price, best[i.name][0]) for i in l.items if i.name in best and i.reference_price]
        X = sum(b * i.qty for i, b, _ in rows); Y = sum(y * i.qty for i, _, y in rows)
        return X, Y, X - Y, rows

    def close_period(self, l, now=None):
        """After posting: current prices become the next period's reference."""
        now = time.time() if now is None else now
        if not l.baseline_store:           # own-price lists: this period's price is the next reference
            for i in l.items: i.reference_price = i.last_price
        l.period_start = l.last_post_at = now; self.save()

# --- published-offers log: the publisher records every offer it posts (dry-run: records what WOULD post) ---
class PublishLog:
    def __init__(self, path="published_log.json"):
        self.path = path
        self.entries = json.load(open(path)) if os.path.exists(path) else []
    def record(self, category, title, price, region="br", ts=None, url=""):
        self.entries.append({"category": category, "title": title, "price": float(price), "region": region,
                             "ts": ts or time.time(), "url": url})
        json.dump(self.entries, open(self.path, "w"), ensure_ascii=False)

HOOKS = {"pt": {"mercado": "QUEM FEZ AS COMPRAS DE MERCADO NO GRUPO DA ONSA ESSA QUINZENA ECONOMIZOU {total}",
                "cosmeticos": "QUEM REPÔS OS COSMÉTICOS NO GRUPO DA ONSA ESSA QUINZENA ECONOMIZOU {total}",
                "farmacia": "QUEM REPÔS A FARMÁCIA NO GRUPO DA ONSA ESSA QUINZENA ECONOMIZOU {total}"},
         "en": {"mercado": "SHOPPERS WHO DID THE GROCERY RUN IN THE GROUP THIS FORTNIGHT SAVED {total}",
                "cosmeticos": "SHOPPERS WHO RESTOCKED BEAUTY IN THE GROUP THIS FORTNIGHT SAVED {total}",
                "farmacia": "SHOPPERS WHO RESTOCKED THE PHARMACY SHELF IN THE GROUP THIS FORTNIGHT SAVED {total}"}}
BASE_LABEL = {"zaffari": "se comprasse no zaffari"}

# her frame (47557579); cosmeticos/farmacia = same mould, topic swapped (my wording, to confirm). {adj} = quinzenal | trimestral | semestral | anual
PT_FRAME = {
    "mercado": ("NO MERCADO {adj} DOS ONSOS", "nossas compras saíram", False),
    "cosmeticos": ("NOS COSMÉTICOS {adj} DOS ONSOS", "nossos cosméticos saíram", True),
    "farmacia": ("NA FARMÁCIA {adj} DOS ONSOS", "nossa farmácia saiu", False)}
KINDS = {"quinzenal": ("QUINZENAL", "QUINZENAIS", "nessa quinzena"), "mensal": ("MENSAL", "MENSAIS", "nesse mês"), "trimestral": ("TRIMESTRAL", "TRIMESTRAIS", "nesse trimestre"),
         "semestral": ("SEMESTRAL", "SEMESTRAIS", "nesse semestre"), "anual": ("ANUAL", "ANUAIS", "nesse ano")}
BASE_PT = {"zaffari": "comprando no mercado",   # her 47578386: the post says "mercado", never the store name (source of prices stays Zaffari)
            "panvel": "comprando na farmácia", "panvel+belshop": "comprando na perfumaria"}   # no store names in posts, any category (47578788)

def _rs(R, v):   # her style: "r$9,50" lowercase, no space
    return "r$" + R.fmt(round(v, 2)).replace("R$", "").strip()

def savings_post(l: ShopList, X, Y, rows=None, bot_handle=None, kind="quinzenal"):
    """Her format, NO item list (47558860):
    🐆 r$X DE ECONOMIA NO MERCADO QUINZENAL DOS ONSOS 🐆 / nessa quinzena, nosso mercado saiu por r$Y /
    comprando no zaffari, sairia por r$Z. X = Z - Y. kind swaps quinzenal/trimestral/semestral/anual."""
    R = regions.get(l.region)
    if R.language == "pt":
        frame, own, plural = PT_FRAME[l.category]
        sing, plu, when = KINDS[kind]
        hook = f"🐆 {_rs(R, X - Y)} DE ECONOMIA {frame.format(adj=plu if plural else sing)} 🐆"
        base = BASE_PT.get(l.baseline_store, "comprando pelo preço de referência")
        return (f"{hook}\n\n{when}, {own} por {_rs(R, Y)}\n\n{base}, sairia por {_rs(R, X)}\n\n" + footer_for(l.region, bot_handle))
    hook = HOOKS[R.language][l.category].format(total=R.fmt(round(X - Y, 2)).strip())
    return f"{hook}\n\nbaseline: <s>{R.fmt(X)}</s>\ngroup: <b>{R.fmt(Y)}</b>\n\n" + footer_for(l.region, bot_handle)

# --- cadence (her audios 47561601, 47565418): quinzenal base + mensal every month; months multiple of 3 -> trimestral; June -> semestral (instead of trimestral);
# January -> anual. Mensal/trimestral/semestral/anual ALL sum the stored quinzenal totals (never the mensal ones) (X and Y) of the period, so the numbers always agree with what was posted.
def long_kinds(month):
    """Long recaps due this month (her audios 47565418, 47567169): MENSAL every month, BUT when a higher one coincides only the
    HIGHEST goes out (dez/mar/set = trimestral, jun = semestral, jan = anual; no mensal). Always in addition to the quinzenal."""
    k = long_kind(month)
    return [k] if k else ["mensal"]

def long_kind(month):
    if month == 1: return "anual"
    if month == 6: return "semestral"
    if month % 3 == 0: return "trimestral"
    return None

def long_window(kind, year, month):
    """(first_month_index, last_month_index) as year*12+month-1, inclusive. Posted at the end of the month (anual: in January, for the previous year)."""
    end = year * 12 + month - 1
    if kind == "anual": return (year - 1) * 12 + 0, (year - 1) * 12 + 11
    if kind == "mensal": return end, end
    return end - (5 if kind == "semestral" else 2), end

def record_recap(l: ShopList, X, Y, ts, path_save=None):
    l.recaps.append({"ts": ts, "X": X, "Y": Y})

def long_post(l: ShopList, kind, year, month, bot_handle=None):
    """mensal/trimestral/semestral/anual use her cascade model (cascade_post, below)."""
    return cascade_post(l, kind, year, month, bot_handle)

def build_due_posts(sl: ShopLists, log: PublishLog, now=None):
    """[(list, text)] for due QUINZENAL recaps with real savings. Never posts; caller routes with output.route_recap (always loud)."""
    out = []
    for l in sl.lists:
        if not sl.due(l, now): continue
        X, Y, saving, rows = sl.savings(l, log, now)
        if saving > 0: out.append((l, savings_post(l, X, Y)))
    return out

# --- CASCADE description (her model 47571806, exact wording per level; replaces my draft) ---
# Each long recap = hook with the saving of the TOP level, then one two-line block per level, highest first, lowest last:
#   anual: ano/semestre/trimestre/mes/quinzena; semestral: semestre/trimestre/mes/quinzena; trimestral: trimestre/mes/quinzena; mensal: mes/quinzena.
# Per level (her words): "nesse ano, nosso mercado saiu por" / "no zaffari, sairia por"; "no semestre, ..." / "no zaffari, sairia por";
# "já no trimestre, ..." / "enquanto no zaffari, sairia por"; "nesse mês, ..." / "no zaffari, teria saído"; "por fim, a quinzena saiu por" / "no zaffari, sairia por".
# The TOP level always opens with "nesse <periodo>" (as her "nesse ano"), and its store line is "no zaffari, sairia por" (except mes: "teria saído").
CASCADE = {"mensal": ["mensal", "quinzenal"], "trimestral": ["trimestral", "mensal", "quinzenal"],
           "semestral": ["semestral", "trimestral", "mensal", "quinzenal"], "anual": ["anual", "semestral", "trimestral", "mensal", "quinzenal"]}
SPAN = {"mensal": 1, "trimestral": 3, "semestral": 6}
OPEN_TOP = {"mensal": "nesse mês", "trimestral": "nesse trimestre", "semestral": "nesse semestre", "anual": "nesse ano"}
OPEN_MID = {"semestral": "no semestre", "trimestral": "já no trimestre", "mensal": "nesse mês"}
BASE_SHORT = {"zaffari": "mercado", "panvel": "farmácia", "panvel+belshop": "perfumaria"}

def _sel(l, lo, hi):
    import datetime
    f = lambda r: (lambda d: d.year * 12 + d.month - 1)(datetime.datetime.fromtimestamp(r["ts"], datetime.timezone.utc))
    return [r for r in l.recaps if lo <= f(r) <= hi]

def _store(l):
    b = BASE_SHORT.get(l.baseline_store, "referência")
    return ("na " if l.baseline_store in ("panvel", "panvel+belshop") else "no ") + b

def _block(l, lvl, top, own, R, X, Y):
    st = _store(l)
    if lvl == "quinzenal":
        return f"<b><i>por fim, a quinzena</i> saiu por {_rs(R, Y)}</b>\n{st}, sairia por {_rs(R, X)}"
    opener = OPEN_TOP[lvl] if top else OPEN_MID.get(lvl, "no " + lvl)
    if lvl == "anual": opener = "nesse ano"
    if lvl == "semestral" and not top: opener = "no semestre"
    if lvl == "mensal":
        store_line = f"{st}, teria saído {_rs(R, X)}"
    elif lvl == "trimestral" and not top:
        store_line = f"enquanto {st}, sairia por {_rs(R, X)}"
    else:
        store_line = f"{st}, sairia por {_rs(R, X)}"
    return f"<b><i>{opener}</i>, {own} por {_rs(R, Y)}</b>\n{store_line}"

def cascade_post(l: ShopList, kind, year, month, bot_handle=None):
    """Long recap in her cascade model. None if nothing was posted in the period or the top-level saving <= 0."""
    R = regions.get(l.region); frame, own, plural = PT_FRAME[l.category]
    lo, hi = long_window(kind, year, month)
    sel = _sel(l, lo, hi)
    if not sel or sum(r["X"] - r["Y"] for r in sel) <= 0: return None
    blocks, top_X, top_Y = [], None, None
    for lvl in CASCADE[kind]:
        if lvl == kind: part = sel
        elif lvl == "quinzenal": part = [max(sel, key=lambda r: r["ts"])]
        else: part = _sel(l, hi - SPAN[lvl] + 1, hi)
        if not part: continue
        X = sum(r["X"] for r in part); Y = sum(r["Y"] for r in part)
        if top_X is None: top_X, top_Y = X, Y
        blocks.append(_block(l, lvl, lvl == kind, own, R, X, Y))
    sing, plu, _ = KINDS[kind]
    hook = f"🐆 {_rs(R, top_X - top_Y)} DE ECONOMIA {frame.format(adj=plu if plural else sing)} 🐆"
    return hook + "\n\n" + "\n\n".join(blocks) + "\n\n" + footer_for(l.region, bot_handle)
