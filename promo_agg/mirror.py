"""BR -> EN mirror group (her requirement, audio 47554491): a separate group that reposts the main BR group's content,
SAME topics, SAME format, translated to English. Dry-run: nothing is sent. Group id/name to be confirmed by her.
Design: mirror from our own already-built post data (title, prices, coupon, link), not from message text, so the
format stays identical and only language changes. Prices stay in BRL (R$) and links stay her BR affiliate links;
the audience is told that in the footer."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
from .converter import ConverterUnavailable

MIRROR_GROUP_ID: Optional[int] = None    # pending: she will confirm the id/name
MIRROR_TOPIC_MAP = None                  # None = same topic ids as the BR group IF the new group has the same topics created in the
                                         # same order; otherwise a {br_topic_id: mirror_topic_id} dict (to be filled when the group exists)

class Translator(ABC):
    @abstractmethod
    def translate(self, text: str, src="pt", dst="en") -> str:
        """Translate plain text. Raise ConverterUnavailable if no translator is configured."""

class StubTranslator(Translator):
    def translate(self, text, src="pt", dst="en"):
        raise ConverterUnavailable("no translator configured")

EN_HOOKS_NOTE = "hooks are translated per category from our own hook list (not machine translation of the BR hook)"
EN_LABELS = {"was_now": "was {old}, now {new}", "coupon": "coupon", "caiu": "price drop!"}   # same lowercase rule as BR
EN_FOOTER = "💡 any marketplace product can get a discount: just paste the link in the onsa bot {bot_handle}\n(prices in R$ / Brazilian stores)"

def mirror_post(p, affiliate_link, translator: Translator, hook_en="", bot_handle=None):
    from .formatter import BOT_HANDLES
    bot_handle = bot_handle or BOT_HANDLES["us"]   # the mirror is the gringo-audience group (her 47642637)
    """Return (topic_id, html) for the mirror group, same structure as the BR post. title is translated (Title Case in EN),
    hook is the English hook (caps), rest lowercase, reviews line kept (same link)."""
    from html import escape
    from .formatter import title_case, cat_emoji, REVIEWS_LINK, REVIEWS_LINES
    from .categories import REGISTRY
    title = title_case(translator.translate(p.title), "en")
    cur = lambda v: f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if v != int(v) else f"R$ {int(v)}"
    lines = []
    if hook_en: lines.append(escape(hook_en.upper()) + "\n")
    lines.append(f"{cat_emoji(p.category)} {escape(title)}\n")
    if p.price is not None:
        if p.old_price and p.old_price > p.price:
            pl = "💵 " + EN_LABELS["was_now"].format(old=f"<s>{cur(p.old_price)}</s>", new=f"<b>{cur(p.price)}</b>")
        else:
            pl = f"💵 <b>{cur(p.price)}</b>"
        if p.discount_pct: pl += f" (-{p.discount_pct}%)"
        lines.append(pl + "\n")
    if p.coupon: lines.append(f"🎟️ {EN_LABELS['coupon']}: <code>{escape(p.coupon.upper())}</code>\n")
    lines.append(f"🔗 {escape(affiliate_link)}\n")
    lines.append(EN_FOOTER.format(bot_handle=bot_handle) + "\n")
    lines.append('🐆 <a href="%s">100%% honest, sincere reviews</a>' % REVIEWS_LINK)
    topic = REGISTRY[p.category].topic_id if hasattr(REGISTRY.get(p.category), "topic_id") else None
    return topic, "\n".join(lines)
