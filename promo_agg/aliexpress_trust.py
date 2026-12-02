"""AliExpress trust filter (her rule, 2 Dec 2026: only TRUSTED stores, very important). Applies to watchlist seeds AND to offers.
FAIL CLOSED: missing data = not trusted = no seed, no publish. Thresholds are my starting guesses, to confirm with her.
Data source is not wired yet (needs AliExpress affiliate API or another permitted source), so today nothing passes."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Thresholds:
    # store
    store_positive_pct_min: float = 95.0        # % positive feedback
    store_age_months_min: int = 24
    store_followers_min: int = 5000
    store_rating_min: float = 4.7               # average, 0-5
    store_review_count_min: int = 500
    # product
    product_rating_min: float = 4.6
    product_review_count_min: int = 100
    product_orders_min: int = 500
    # badges: an official/brand store or Choice item skips ONLY the followers requirement; ratings and reviews are always required
    badge_waives_followers: bool = True

@dataclass
class TrustData:
    store_id: Optional[str] = None
    store_name: Optional[str] = None
    store_positive_pct: Optional[float] = None
    store_age_months: Optional[int] = None
    store_followers: Optional[int] = None
    store_rating: Optional[float] = None
    store_review_count: Optional[int] = None
    official_store: Optional[bool] = None       # official/brand store badge when present
    choice: Optional[bool] = None               # AliExpress Choice badge when present
    product_rating: Optional[float] = None
    product_review_count: Optional[int] = None
    product_orders: Optional[int] = None

@dataclass
class TrustResult:
    trusted: bool
    reasons: list = field(default_factory=list)   # why not (or empty)

def _need(val, name, reasons):
    if val is None:
        reasons.append(f"missing {name}")
        return False
    return True

def evaluate(d: Optional[TrustData], t: Thresholds = Thresholds(), product=True):
    """product=False evaluates the STORE only (for seeds); product=True also checks the product (for offers)."""
    if d is None:
        return TrustResult(False, ["no trust data"])
    r = []
    badge = bool(d.official_store or d.choice)
    checks = [("store_positive_pct", d.store_positive_pct, t.store_positive_pct_min),
              ("store_age_months", d.store_age_months, t.store_age_months_min),
              ("store_rating", d.store_rating, t.store_rating_min),
              ("store_review_count", d.store_review_count, t.store_review_count_min)]
    if not (badge and t.badge_waives_followers):
        checks.append(("store_followers", d.store_followers, t.store_followers_min))
    if product:
        checks += [("product_rating", d.product_rating, t.product_rating_min),
                   ("product_review_count", d.product_review_count, t.product_review_count_min),
                   ("product_orders", d.product_orders, t.product_orders_min)]
    for name, val, mn in checks:
        if _need(val, name, r) and val < mn:
            r.append(f"{name} {val} < {mn}")
    return TrustResult(not r, r)

class TrustSource(ABC):
    @abstractmethod
    def lookup(self, product_url_or_store_id: str) -> Optional[TrustData]:
        """Return TrustData or None. Real source pending (AliExpress affiliate API / other permitted source)."""

class NoTrustSource(TrustSource):
    def lookup(self, key):
        return None      # nothing is trusted until a real source exists

def add_store_seed(watchlist, store_id, data: Optional[TrustData], region="*", category=None, label="", t=Thresholds()):
    """Register an AliExpress store as a seed ONLY if the store passes the trust filter. Returns TrustResult."""
    from .watchlist import WatchItem
    res = evaluate(data, t, product=False)
    if res.trusted:
        watchlist.add(WatchItem("youtube_channel", region, term="", product_url=f"aliexpress-store:{store_id}",
                                category=category, label=label))
    return res
