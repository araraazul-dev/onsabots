"""Discount resolution: best coupon/cashback for a product link. Stubs only."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
from .converter import LinkConverter, ConverterUnavailable

@dataclass
class DiscountOffer:
    source: str                  # e.g. coupon_db, cashback_platform
    description: str
    coupon: Optional[str] = None
    cashback_pct: Optional[float] = None
    link: Optional[str] = None   # link that applies the discount, if the source gives one

class DiscountSource(ABC):
    @abstractmethod
    def find(self, store: str, product_url: str) -> list:
        """Return DiscountOffer list. Raise ConverterUnavailable if not configured."""

class CouponSource(DiscountSource):
    def find(self, store, product_url):
        raise ConverterUnavailable("no coupon source configured")

class CashbackSource(DiscountSource):
    """Cashback platform / affiliate network deeplinks. Needs account + terms review."""
    def find(self, store, product_url):
        raise ConverterUnavailable("no cashback platform configured")

class DiscountResolver:
    def __init__(self, *sources):
        self.sources = sources
    def best(self, store, product_url):
        offers = []
        for s in self.sources:
            try:
                offers += s.find(store, product_url)
            except ConverterUnavailable:
                continue
        offers.sort(key=lambda o: (o.cashback_pct or 0, bool(o.coupon)), reverse=True)
        return offers[0] if offers else None

class ConversionBot:
    """User sends a product link -> (1) her affiliate link, (2) discounted link. Dry-run."""
    def __init__(self, converter: LinkConverter, resolver: DiscountResolver):
        self.converter, self.resolver = converter, resolver
    def handle(self, store, product_url):
        out = {"affiliate_link": None, "discount": None, "status": []}
        try:
            out["affiliate_link"] = self.converter.convert(store, product_url)
        except ConverterUnavailable:
            out["status"].append("affiliate_conversion_pending")
        out["discount"] = self.resolver.best(store, product_url)
        if out["discount"] is None:
            out["status"].append("no_discount_source")
        return out
