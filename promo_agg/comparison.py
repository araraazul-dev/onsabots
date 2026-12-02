"""comparison_post: 'supermarket price vs our price' for the mercado category.
Supermarket reference prices need a real source (to verify); here they are an input."""
from html import escape
from .formatter import footer_for, title_case
from . import regions

def comparison_post(items, affiliate_link, description="", footer=None, bot_handle=None, region="br"):
    R = regions.get(region); L = R.labels; _brl = R.fmt
    """items: list of dicts {name, market_price, our_price}. Totals computed here."""
    lines = []
    for i in items:
        lines.append(f"• {escape(title_case(i['name'], R.language))}: <s>{_brl(i['market_price'])}</s> → <b>{_brl(i['our_price'])}</b>")
    market = sum(i["market_price"] for i in items)
    ours = sum(i["our_price"] for i in items)
    pct = round((1 - ours / market) * 100)
    head = (escape(description) + "\n\n") if description else ""
    return (f"{head}🛒 <b>{L['market_title']}</b>\n\n" + "\n".join(lines) +
            f"\n\n{L['market']}: <s>{_brl(market)}</s>\n{L['here']}: <b>{_brl(ours)}</b> (-{pct}%, {L['saving']} {_brl(market - ours)})"
            f"\n\n🔗 {escape(affiliate_link)}\n\n" + footer_for(region, bot_handle, footer))
