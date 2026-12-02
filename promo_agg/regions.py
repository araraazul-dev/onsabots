"""Per-region config. Same engine, one config per group (BR, UK, US). Topic/category set is per region too."""
import re
from dataclasses import dataclass, field

@dataclass
class Region:
    key: str
    language: str                    # pt | en
    currency_symbol: str
    thousands: str
    decimal: str
    price_regex: str                 # captures the numeric part
    stores: dict                     # store_key -> domain regex
    labels: dict                     # post wording
    footer: str                      # DRAFT text per region, to approve
    categories: list = field(default_factory=list)   # category keys active in this region (topics)
    affiliate_programs_verified: bool = False

    def parse_number(self, s):
        return float(s.replace(self.thousands, "").replace(self.decimal, ".")) if s else None

    def fmt(self, v):
        s = f"{v:,.2f}".replace(",", "T").replace(".", "D").replace("T", self.thousands).replace("D", self.decimal)
        if s.endswith(self.decimal + "00"):
            s = s[:-3]
        return self.currency_symbol + s

ALL_CATS = list(__import__("promo_agg.categories", fromlist=["x"]).REGISTRY)

PT = {"was_now": "de {old} por {new}", "now": "{new}", "coupon": "cupom", "caiu": "caiu!",
      "market_title": "mercado: quanto custaria x quanto sai aqui", "market": "no supermercado", "here": "aqui", "saving": "economia de"}
EN = {"was_now": "was {old}, now {new}", "now": "{new}", "coupon": "Code", "caiu": "Price drop!",
      "market_title": "Supermarket price vs our price", "market": "At the supermarket", "here": "Here", "saving": "you save"}

REGIONS = {
    "br": Region("br", "pt", "R$ ", ".", ",", r"R\$\s*([\d.]+,\d{2}|\d+)",
                 {"shopee": r"(shopee\.com\.br|s\.shopee\.com\.br|shope\.ee)",
                  "amazon": r"(amazon\.com\.br|amzn\.to|a\.co|link\.amazon|amzlink\.to)",
                  "aliexpress": r"(aliexpress\.com|s\.click\.aliexpress\.com|a\.aliexpress\.com)",
                  "etsy": r"(etsy\.com|etsy\.me)",
                  "mercadolivre": r"(mercadolivre\.com\.br|mercadolibre|meli\.la)",
                  "shein": r"(br\.shein\.com|shein\.com\.br|shein\.top|api-shein\.shein\.com|onelink\.shein\.com)"},
                 PT, "💡 qualquer produto de marketplace pode ganhar desconto: só colar o link no robozinho da onsa {bot_handle}",
                 ALL_CATS),
    # UK / US: PLACEHOLDERS. Store list, wording, topics and footer to be defined with her; programs unverified.
    "uk": Region("uk", "en", "£", ",", ".", r"£\s*([\d,]+\.\d{2}|[\d,]+)",
                 {"amazon_uk": r"(amazon\.co\.uk|amzn\.to|a\.co)",
                  "etsy": r"(etsy\.com|etsy\.me)",
                  "ebay_uk": r"(ebay\.co\.uk|ebay\.us)",
                  "shein": r"(shein\.co\.uk|uk\.shein\.com|shein\.top|api-shein\.shein\.com|onelink\.shein\.com)",
                  "aliexpress": r"(aliexpress\.com|s\.click\.aliexpress\.com|a\.aliexpress\.com)"},
                 EN, "💡 Any marketplace product can get a discount: paste the link in the bot {bot_handle}",
                 ALL_CATS),
    "us": Region("us", "en", "$", ",", ".", r"\$\s*([\d,]+\.\d{2}|[\d,]+)",
                 {"amazon_us": r"(amazon\.com(?!\.br)|amzn\.to|a\.co)",
                  "ebay_us": r"(ebay\.com|ebay\.us)",
                  "etsy": r"(etsy\.com|etsy\.me)",
                  "walmart": r"(walmart\.com)",
                  "shein": r"(//(?:www\.|us\.|m\.)?shein\.com|shein\.top|api-shein\.shein\.com|onelink\.shein\.com)",
                  "aliexpress": r"(aliexpress\.com|s\.click\.aliexpress\.com|a\.aliexpress\.com)"},
                 EN, "💡 Any marketplace product can get a discount: paste the link in the bot {bot_handle}",
                 ALL_CATS),
}
DEFAULT_REGION = "br"

def get(key):
    return REGIONS.get(key or DEFAULT_REGION, REGIONS[DEFAULT_REGION])

def store_for_url(url, region_key=None):
    """Return (region_key, store_key). With region given, only that region's stores are tried."""
    keys = [region_key] if region_key else list(REGIONS)
    for rk in keys:
        for store, rx in REGIONS[rk].stores.items():
            if re.search(rx, url, re.I):
                return rk, store
    return None, None
