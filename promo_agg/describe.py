"""Original description/hook generator in the reference-group style (see STYLE_GUIDE.md)."""
import random, zlib
from .categories import REGISTRY, DEFAULT_KEY

def hook(category, seed="", language="pt"):
    c = REGISTRY.get(category, REGISTRY[DEFAULT_KEY])
    opts = (c.hooks_en or REGISTRY[DEFAULT_KEY].hooks_en) if language == "en" else (c.hooks or REGISTRY[DEFAULT_KEY].hooks)
    return f"{opts[zlib.crc32(seed.encode()) % len(opts)]} {c.emoji}"

def describe(promo, extra_note=""):
    """Return the opening hook line (+ optional note like 'selecione Programe e Poupe')."""
    from . import regions
    line = hook(promo.category, promo.source_message_id + promo.title, regions.get(promo.region).language)
    return line + (("\n" + extra_note) if extra_note else "")
