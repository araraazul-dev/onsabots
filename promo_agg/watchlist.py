"""Interest watchlist: items she cares about get a priority boost in the offer score (notify.score).
Sources: (1) Amazon storefronts of influencers she follows (the influencer's country sets the region),
(2) her own Shopee favorites, (3) manual picks sent in chat. Data for 1 and 2 comes from her (not available yet)."""
import json, os, re
from dataclasses import dataclass, asdict, field
from typing import Optional

SOURCES = ("amazon_storefront", "shopee_favorites", "manual", "youtube_channel")
DEFAULT_BOOST = {"amazon_storefront": 20, "shopee_favorites": 25, "manual": 25, "youtube_channel": 15}   # score points, guesses to tune
EXACT_MATCH_BONUS = 10   # same product (id/url) vs only the term matched
RELATED_FACTOR = 0.6     # related/analog product (synonym cluster): fraction of the item's boost
CATEGORY_FACTOR = 0.25   # same category as the item, no term overlap (weak signal); 0 disables

# Items are SEEDS: related terms expand them. Starter clusters (PT/EN), to refine with her. Add per item via WatchItem.related.
RELATED_TERMS = {
    "kit de tricô": ["agulha de tricô", "agulhas de tricô", "lã", "novelo", "tricô", "máquina de tricô", "knitting needles", "yarn", "knitting"],
    "kit de crochê": ["agulha de crochê", "crochê", "novelo", "linha", "barbante", "amigurumi", "crochet hook", "crochet", "yarn"],
    "kit de bordado": ["bastidor", "linha de bordar", "agulha de bordar", "bordado", "embroidery hoop", "embroidery", "cross stitch"],
    "cerâmica fria": ["massa de modelar", "biscuit", "argila", "modelagem", "air dry clay", "polymer clay", "sculpting tools"],
    "polygel": ["poly gel", "gel construtor", "builder gel", "nail extension", "alongamento de unhas"],
    "nail tips": ["tips", "tips de unha", "unha postiça", "unhas postiças", "press-on", "false nails", "dual form"],
    "matcha": ["chawan", "chasen", "batedor de matcha", "chá verde", "kit de chá", "bule", "matcha whisk", "green tea", "tea set", "teapot"],
    "chá": ["infusor", "bule", "xícara", "kit de chá", "tea infuser", "teapot", "tea set", "tea"],
}
RELATED_TERMS = {k.lower(): v for k, v in RELATED_TERMS.items()}

@dataclass
class WatchItem:
    source: str
    region: str = "br"
    term: str = ""                    # keyword/phrase matched against the post title
    product_url: str = ""             # exact product when known
    category: Optional[str] = None
    label: str = ""                   # e.g. influencer name, "favorito"
    boost: Optional[float] = None     # overrides default per source
    related: list = field(default_factory=list)   # extra analog terms for this seed (added to RELATED_TERMS)

def _hit(term, title):
    return bool(term) and re.search(r"\b" + re.escape(term.lower()), title) is not None

def _pid(url):
    """Best-effort product id from a URL (Amazon /dp/ASIN, Shopee i.SHOP.ITEM, Etsy /listing/ID). Short links: none."""
    for rx in (r"/dp/([A-Z0-9]{10})", r"/gp/product/([A-Z0-9]{10})", r"i\.(\d+\.\d+)", r"/listing/(\d+)"):
        m = re.search(rx, url or "")
        if m:
            return m.group(1)
    return None

class Watchlist:
    def __init__(self, path="watchlist_interests.json"):
        self.path = path
        self.items = [WatchItem(**i) for i in json.load(open(path))] if os.path.exists(path) else []

    def add(self, item: WatchItem):
        assert item.source in SOURCES
        self.items.append(item); self.save()

    def save(self):
        json.dump([asdict(i) for i in self.items], open(self.path, "w"), ensure_ascii=False)

    def match(self, promo):
        """Return the best (boost, item) for a Promo, or (0, None). Only items of the promo's region."""
        best = (0, None)
        title = (promo.title or "").lower()
        pid = _pid(promo.product_url)
        for it in self.items:
            if it.region not in (promo.region, "*"):   # "*" = any region (global stores such as AliExpress)
                continue
            base = it.boost if it.boost is not None else DEFAULT_BOOST[it.source]
            exact = bool(pid and _pid(it.product_url) == pid)
            termhit = _hit(it.term, title)
            if exact or termhit:
                b = base + (EXACT_MATCH_BONUS if exact else 0)
            elif any(_hit(r, title) for r in list(RELATED_TERMS.get(it.term.lower(), [])) + list(it.related)):
                b = base * RELATED_FACTOR        # analog/related product of the seed
            elif CATEGORY_FACTOR and it.category and it.category == promo.category:
                b = base * CATEGORY_FACTOR       # same category only: weak boost
            else:
                continue
            if b > best[0]:
                best = (b, it)
        return best

# --- hooks for importers (data to be provided by her) ---
def import_storefront(urls_by_influencer):
    """Amazon storefront products per influencer -> WatchItems. Needs her list; country sets region. Not implemented."""
    raise NotImplementedError("pending: influencer names/links from her; scraping/API permission to verify")

def import_shopee_favorites():
    """Her Shopee favorites via Shopee API when active, else from prints/links she sends. Not implemented."""
    raise NotImplementedError("pending: Shopee API access or her prints/links")
