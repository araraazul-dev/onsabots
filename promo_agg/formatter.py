"""Build an original post (HTML parse mode). Region-aware. Never copies source text or links."""
from html import escape
from .models import Promo
from .categories import REGISTRY, DEFAULT_KEY
from . import regions

PARSE_MODE = "HTML"
TEMPLATE = "{description}{emoji} {title}\n\n{price_line}{coupon_line}🔗 {link}"
BOT_HANDLES = {"br": "@onsinhabot", "uk": "@onsinhasbot", "us": "@onsinhasbot"}   # her 47642637: @onsinhabot = BR bot, @onsinhasbot = gringo bot (US/UK)
BOT_HANDLE = BOT_HANDLES["br"]   # default (BR); kept for callers that pass no handle
REVIEWS_LINK = "https://t.me/xXonsinhapintadaXx/16"   # her reviews link (msg 47544683)
REVIEWS_LINES = {"pt": '🐆 <a href="{link}">reviews 100% honestas e sinceras</a>'}   # BR only for now; uk/us none until defined
FOOTER = None                        # None = use the region's footer; set a string to override everywhere

ACRONYMS = {"LED","UV","USB","TV","HD","FHD","UHD","4K","8K","SSD","HDD","GB","TB","MB","SPF","PC","RGB","LCD","OLED","HDMI","WIFI","WI-FI","GPS","DVD","CD","PS4","PS5","USB-C","LED","BPA","NFC","AC","DC","LGBT","DIY","PDF","BR","UK","US","USA","3D","2D","UVA","UVB","FPS","RAM","CPU","GPU","MDF","PVC","EVA","TPU","ABS","IPX7","IPX5","IPA"}
SMALL_PT = {"de","da","do","das","dos","e","com","para","por","em","no","na","a","o","as","os","um","uma","ou","sem"}
SMALL_EN = {"of","and","the","a","an","for","with","in","on","to","or"}
UNITS = {"ml","g","kg","mg","l","cm","mm","m","w","v","mah","oz","lb","ft","hz","khz","mhz","ghz","gb","tb","mb","un","und","pcs","pç","pct"}

def title_case(text, language="pt"):
    """Iniciais Maiúsculas. Keeps acronyms (LED, UV, USB), mixed-case brands (iPhone, JBL kept if all caps short?),
    units after numbers (30ml) and small connector words lowercase (except first word)."""
    import re
    small = SMALL_PT if language == "pt" else SMALL_EN
    out = []
    for i, w in enumerate((text or "").split()):
        core = w.strip("()[],.:;!\"'")
        up = core.upper()
        if up in ACRONYMS:
            out.append(w.replace(core, up)); continue
        if re.fullmatch(r"\d+[.,]?\d*(ml|g|kg|mg|l|cm|mm|m|w|v|mah|oz|hz|gb|tb|mb|un|pcs)", core, re.I):
            out.append(w.lower().replace(core.lower(), core.lower())); continue
        if core.lower() in UNITS and i > 0 and re.search(r"\d", text.split()[i-1]):
            out.append(w.lower()); continue
        if re.search(r"\d", core) and re.search(r"[A-Za-z]", core) and core.isupper():   # model codes: 510BT, 128GB
            out.append(w); continue
        if not text.isupper() and core.isupper() and core.isalpha() and len(core) <= 3 and core.lower() not in small:   # short brands: JBL, HP
            out.append(w); continue
        if re.search(r"[a-z]", core) and re.search(r"[A-Z]", core[1:]):   # iPhone, PlayStation, eBay
            out.append(w); continue
        if i > 0 and core.lower() in small:
            out.append(w.lower()); continue
        parts = re.split(r"(-|/)", w)
        out.append("".join(x if x in "-/" else (x if x.upper() in ACRONYMS and x.isupper() else x[:1].upper() + x[1:].lower()) for x in parts)
                   if not re.search(r"[A-Z]{2,}", core) or core.isupper() else w)
    return " ".join(out)

def cat_emoji(key):
    return REGISTRY.get(key, REGISTRY[DEFAULT_KEY]).emoji

def _brl(v, region="br"):
    return regions.get(region).fmt(v)

def price_html(old, new, region="br"):
    R = regions.get(region)
    return "💵 " + R.labels["was_now"].format(old=f"<s>{R.fmt(old)}</s>", new=f"<b>{R.fmt(new)}</b>")

def footer_for(region="br", bot_handle=None, footer=None):
    f = footer or FOOTER or regions.get(region).footer
    out = f.format(bot_handle=bot_handle or BOT_HANDLES.get(region, BOT_HANDLE))
    rl = REVIEWS_LINES.get(regions.get(region).language)
    if rl and REVIEWS_LINK and footer is None and FOOTER is None:
        out += "\n\n" + rl.format(link=escape(REVIEWS_LINK))
    return out

def format_post(p: Promo, affiliate_link: str, template=TEMPLATE, description="", footer=None,
                bot_handle=None):
    R = regions.get(p.region)
    price_line = ""
    if p.price is not None:
        if p.old_price and p.old_price > p.price:
            price_line = price_html(p.old_price, p.price, p.region)
        else:
            price_line = "💵 " + R.labels["now"].format(new=f"<b>{R.fmt(p.price)}</b>")
        if p.discount_pct:
            price_line += f" (-{p.discount_pct}%)"
        price_line += "\n\n"
    coupon_line = f"🎟️ {R.labels['coupon']}: <code>{escape(p.coupon.upper())}</code>\n\n" if p.coupon else ""
    desc = escape(description) + "\n\n" if description else ""
    body = template.format(emoji=cat_emoji(p.category), title=escape(title_case(p.title, R.language) if p.title else "Oferta"), description=desc,
                           price_line=price_line, coupon_line=coupon_line, link=escape(affiliate_link)).strip()
    return body + "\n\n" + footer_for(p.region, bot_handle, footer)
