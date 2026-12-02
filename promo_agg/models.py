from dataclasses import dataclass, field
from typing import Optional


@dataclass
class SourceMessage:
    group: str
    message_id: str
    text: str
    urls: list = field(default_factory=list)

@dataclass
class Promo:
    source_group: str
    source_message_id: str
    store: str                 # shopee | amazon | mercadolivre
    product_url: str           # original (only used for conversion, never reposted)
    title: str
    price: Optional[float]
    old_price: Optional[float]
    coupon: Optional[str]
    category: str
    discount_pct: Optional[int] = None
    region: str = "br"
