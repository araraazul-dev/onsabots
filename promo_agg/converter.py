"""Affiliate link conversion. Interface + stub; real backends plug in later."""
from abc import ABC, abstractmethod

class ConverterUnavailable(Exception):
    pass

class LinkConverter(ABC):
    @abstractmethod
    def convert(self, store: str, product_url: str) -> str:
        """Return the user's own affiliate link for product_url."""

class ShopeeAPIConverter(LinkConverter):
    """Waiting for Shopee Affiliate API access (app id/secret). Not wired."""
    def __init__(self, app_id=None, secret=None):
        self.app_id, self.secret = app_id, secret
    def convert(self, store, product_url):
        if not (self.app_id and self.secret):
            raise ConverterUnavailable("Shopee API credentials not available yet")
        raise NotImplementedError("implement generateShortLink call once API is released")

class NetworkConverter(LinkConverter):
    """Placeholder for an affiliate network (Lomadee/Awin) if chosen later."""
    def convert(self, store, product_url):
        raise ConverterUnavailable("no affiliate network configured")

class ChainConverter(LinkConverter):
    def __init__(self, *converters):
        self.converters = converters
    def convert(self, store, product_url):
        for c in self.converters:
            try:
                return c.convert(store, product_url)
            except (ConverterUnavailable, NotImplementedError):
                continue
        raise ConverterUnavailable("no converter available")

class AliExpressConverter(LinkConverter):
    """Pending: AliExpress affiliate/portals API credentials."""
    def __init__(self, app_key=None, secret=None):
        self.app_key, self.secret = app_key, secret
    def convert(self, store, product_url):
        if not (self.app_key and self.secret):
            raise ConverterUnavailable("AliExpress affiliate credentials not available")
        raise NotImplementedError("implement link generation once credentials exist")

class AmazonAssociatesConverter(LinkConverter):
    """Amazon Associates is per country (BR, UK, US each need their own account/tag). Stub."""
    def __init__(self, region, tag=None):
        self.region, self.tag = region, tag
    def convert(self, store, product_url):
        if not self.tag:
            raise ConverterUnavailable(f"Amazon Associates {self.region} tag not available")
        # link de afiliado da Amazon = a URL do produto com ?tag=<store id>. Sem desconto: so rastreia a comissao.
        import urllib.parse as up
        p = up.urlsplit(product_url)
        q = [(k, v) for k, v in up.parse_qsl(p.query) if k != "tag"] + [("tag", self.tag)]
        return up.urlunsplit((p.scheme, p.netloc, p.path, up.urlencode(q), ""))

class EbayPartnerConverter(LinkConverter):
    def __init__(self, region, campaign_id=None):
        self.region, self.campaign_id = region, campaign_id
    def convert(self, store, product_url):
        raise ConverterUnavailable(f"eBay Partner Network {self.region} not configured")

class WalmartConverter(LinkConverter):
    def convert(self, store, product_url):
        raise ConverterUnavailable("Walmart affiliate not configured")

class StoreRouterConverter(LinkConverter):
    """Dispatch by store key (store keys are unique per region: amazon_uk, amazon_us, ...)."""
    def __init__(self, mapping):
        self.mapping = mapping
    def convert(self, store, product_url):
        c = self.mapping.get(store)
        if not c:
            raise ConverterUnavailable(f"no converter for {store}")
        return c.convert(store, product_url)

class SheinConverter(LinkConverter):
    """SHEIN affiliate program differs per region (own program and/or networks such as Awin/CJ). Unverified. Stub."""
    def __init__(self, region):
        self.region = region
    def convert(self, store, product_url):
        raise ConverterUnavailable(f"SHEIN affiliate {self.region} not configured")

class EtsyRakutenConverter(LinkConverter):
    """Etsy affiliate program runs via Rakuten Advertising (reported moved from Awin, 30 Jun 2026; unverified by me).
    Stub: needs Rakuten publisher account + approval for the Etsy program."""
    def convert(self, store, product_url):
        raise ConverterUnavailable("Etsy via Rakuten not configured")

def default_converter(region):
    if region == "uk":
        return StoreRouterConverter({"amazon_uk": AmazonAssociatesConverter("uk"), "ebay_uk": EbayPartnerConverter("uk"),
                                     "aliexpress": AliExpressConverter(),
                                     "shein": SheinConverter("uk"), "etsy": EtsyRakutenConverter()})
    if region == "us":
        return StoreRouterConverter({"amazon_us": AmazonAssociatesConverter("us"), "ebay_us": EbayPartnerConverter("us"),
                                     "walmart": WalmartConverter(), "aliexpress": AliExpressConverter(),
                                     "shein": SheinConverter("us"), "etsy": EtsyRakutenConverter()})
    return StoreRouterConverter({"shopee": ShopeeAPIConverter(), "amazon": AmazonAssociatesConverter("br"),
                                 "mercadolivre": NetworkConverter(), "aliexpress": AliExpressConverter(),
                                 "shein": SheinConverter("br"), "etsy": EtsyRakutenConverter()})
