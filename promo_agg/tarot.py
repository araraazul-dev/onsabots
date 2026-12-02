"""Tarot draws for /tarot (major+minor, 78 cards). Summaries come from tarot_resumos.json
(pluggable; content agent supplies it). Missing summaries fall back to a placeholder."""
import json, os, secrets

MAJORS_PT = ["o louco","o mago","a sacerdotisa","a imperatriz","o imperador","o hierofante","os amantes","o carro","a justiça","o eremita","a roda da fortuna","a força","o enforcado","a morte","a temperança","o diabo","a torre","a estrela","a lua","o sol","o julgamento","o mundo"]
MAJORS_EN = ["the fool","the magician","the high priestess","the empress","the emperor","the hierophant","the lovers","the chariot","justice","the hermit","wheel of fortune","strength","the hanged man","death","temperance","the devil","the tower","the star","the moon","the sun","judgement","the world"]
SUITS_PT = ["copas","espadas","paus","ouros"]
SUITS_EN = ["cups","swords","wands","pentacles"]
RANKS_PT = ["ás","dois","três","quatro","cinco","seis","sete","oito","nove","dez","valete","cavaleiro","rainha","rei"]
RANKS_EN = ["ace","two","three","four","five","six","seven","eight","nine","ten","page","knight","queen","king"]

_R = secrets.SystemRandom()

def deck(lang):
    d = [f"arcano maior: {n}" if lang == "br" else f"major arcana: {n}" for n in (MAJORS_PT if lang == "br" else MAJORS_EN)]
    suits = SUITS_PT if lang == "br" else SUITS_EN
    ranks = RANKS_PT if lang == "br" else RANKS_EN
    for s in suits:
        for r in ranks:
            d.append(f"{r} de {s}" if lang == "br" else f"{r} of {s}")
    return d

def _resumos():
    try:
        return json.load(open(os.path.join(os.path.dirname(__file__), "tarot_resumos.json")))
    except Exception:
        return {}

def draw(n, lang):
    cards = _R.sample(deck(lang), n)
    res = _resumos().get(lang, {})
    out = []
    for c in cards:
        out.append((c, res.get(c, "resumo em breve ✨" if lang == "br" else "summary coming soon ✨")))
    return out
