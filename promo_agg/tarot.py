"""Tarot draws for /tarot (major+minor, 78 cards from tarot_resumos.json - Tarot Solar/Aton Gondim course,
converted 48285605-file; imagem field pluggable for Rider-Waite art). secrets.SystemRandom shuffle,
full deck reshuffled each draw, no repeats within a draw."""
import json, os, secrets

_R = secrets.SystemRandom()

def _cards():
    p = os.path.join(os.path.dirname(__file__), "tarot_resumos.json")
    return json.load(open(p))

def draw(n, lang):
    deck = list(_cards().items())
    _R.shuffle(deck)
    out = []
    for cid, c in deck[:n]:
        nome = c["nome_pt"] if lang == "br" else c["nome_en"]
        resumo = c["resumo_pt"] if lang == "br" else c["resumo_en"]
        out.append((cid, nome, resumo, c.get("sim_nao"), c.get("imagem")))
    return out
