"""Prepared (NOT executed) storefront discovery for influencer Instagram profiles she will send.
For each handle: find an Amazon storefront (amazon.<tld>/shop/<handle> or a link in the bio), its country, and the profile's niche,
then register it in the watchlist so related promos get priority. No network calls here: the checker is injected, so this can be
tested offline. Nothing runs until she sends the list and a source/permission for reading profiles is settled."""
import re
from dataclasses import dataclass, field
from typing import Optional
from .watchlist import Watchlist, WatchItem

# Amazon domain -> region (the influencer's country sets the group region)
AMAZON_DOMAINS = {"amazon.com.br": "br", "amazon.co.uk": "uk", "amazon.com": "us"}
SHOP_URL = "https://www.{domain}/shop/{handle}"
BIO_LINK_RE = re.compile(r"https?://(?:www\.)?(amazon\.(?:com\.br|co\.uk|com))/(?:shop|stores)/[\w.\-/]+|https?://(?:amzn\.to|a\.co)/\w+", re.I)

@dataclass
class ProfileInput:
    handle: str                      # Instagram handle, without @
    niche_hint: str = ""             # what she says the profile is about, if she told us
    region_hint: Optional[str] = None

@dataclass
class StorefrontFinding:
    handle: str
    storefront_url: Optional[str] = None
    region: Optional[str] = None
    niche: str = ""                  # category key from the registry (best guess from bio/hint)
    how_found: str = ""              # 'bio_link' | 'shop_url_probe' | 'not_found'
    notes: list = field(default_factory=list)

def candidate_urls(handle):
    return [SHOP_URL.format(domain=d, handle=handle) for d in AMAZON_DOMAINS]

def region_from_url(url):
    for d, r in AMAZON_DOMAINS.items():
        if d in (url or ""):
            return r
    return None    # short links (amzn.to, a.co) hide the country: must be resolved by opening them

def classify_niche(text):
    from .detector import classify
    return classify(text) if text.strip() else ""

def check_profile(p: ProfileInput, fetch_bio, probe_url):
    """fetch_bio(handle) -> bio text + links (str); probe_url(url) -> bool (storefront exists). Both injected.
    Order: link in bio first, then probe amazon.<tld>/shop/<handle> for each country."""
    f = StorefrontFinding(p.handle)
    bio = fetch_bio(p.handle) or ""
    f.niche = p.niche_hint and classify_niche(p.niche_hint) or classify_niche(bio)
    m = BIO_LINK_RE.search(bio)
    if m:
        f.storefront_url, f.how_found = m.group(0), "bio_link"
        f.region = region_from_url(f.storefront_url) or p.region_hint
        if f.region is None:
            f.notes.append("short link: country unknown until it is opened")
        return f
    for u in candidate_urls(p.handle):
        if probe_url(u):
            f.storefront_url, f.region, f.how_found = u, region_from_url(u), "shop_url_probe"
            return f
    f.how_found = "not_found"
    return f

def register(findings, watchlist: Watchlist):
    """Add a watchlist seed per found storefront (term = niche keywords via category; products come from the storefront import)."""
    n = 0
    for f in findings:
        if f.storefront_url and f.region:
            watchlist.add(WatchItem("amazon_storefront", f.region, category=f.niche or None, label=f"@{f.handle}",
                                    product_url=f.storefront_url))
            n += 1
    return n
