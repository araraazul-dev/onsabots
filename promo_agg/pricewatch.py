"""PriceWatch: watched-product catalog, periodic price check, drop trigger, 'Caiu!' post. Stub source."""
import json, os, time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field, asdict
from typing import Optional
from .converter import ConverterUnavailable
from .models import Promo
from html import escape
from .formatter import price_html, cat_emoji, title_case, footer_for
from . import regions

@dataclass
class WatchedProduct:
    store: str
    product_url: str
    title: str
    category: str = "domesticos"
    region: str = "br"
    origin: str = "manual"            # source_group | user_interest | manual
    last_price: Optional[float] = None
    reference_price: Optional[float] = None   # highest/typical price seen
    history: list = field(default_factory=list)   # [(ts, price)]

class PriceSource(ABC):
    @abstractmethod
    def get_price(self, store: str, product_url: str) -> float:
        """Current price. Raise ConverterUnavailable if no source is configured."""

class StubPriceSource(PriceSource):
    """Real source (official API or permitted scraping) is decided in the verification phase."""
    def get_price(self, store, product_url):
        raise ConverterUnavailable("no price source configured")

class PriceWatch:
    def __init__(self, source: PriceSource, path="watchlist.json", min_drop_pct=10):
        self.source, self.path, self.min_drop_pct = source, path, min_drop_pct
        self.items = [WatchedProduct(**i) for i in json.load(open(path))] if os.path.exists(path) else []

    def add(self, item: WatchedProduct):
        if not any(i.product_url == item.product_url for i in self.items):
            self.items.append(item); self.save()

    def save(self):
        json.dump([asdict(i) for i in self.items], open(self.path, "w"), ensure_ascii=False)

    def check_all(self):
        """Return list of (item, old_price, new_price) for drops >= min_drop_pct. Does not post."""
        drops = []
        for it in self.items:
            try:
                price = self.source.get_price(it.store, it.product_url)
            except ConverterUnavailable:
                return drops   # source not configured: stop quietly
            it.history.append((time.time(), price))
            ref = it.last_price
            if ref and price < ref and (ref - price) / ref * 100 >= self.min_drop_pct:
                drops.append((it, ref, price))
            it.last_price = price
            it.reference_price = max(filter(None, [it.reference_price, price]))
        self.save()
        return drops

def format_drop_post(it: WatchedProduct, old, new, affiliate_link, description="",
                     footer=None, bot_handle=None):
    pct = round((1 - new / old) * 100)
    head = (escape(description) + "\n\n") if description else ""
    return (f"{head}📉 <b>{regions.get(it.region).labels['caiu']}</b> {cat_emoji(it.category)} {escape(title_case(it.title, regions.get(it.region).language))}\n\n"
            f"{price_html(old, new, it.region)} (-{pct}%)\n\n🔗 {escape(affiliate_link)}\n\n"
            + footer_for(it.region, bot_handle, footer))
