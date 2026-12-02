"""Tarot draws for /tarot (78 cards, tarot_resumos.json - v4: legendas do curso Tarot Solar/Aton Gondim,
campo legenda = titulo/astrologia/texto em minusculas; EN usa nome_en+resumo_en ate chegar traducao do Athos;
sim/nao do mapadozodiaco). secrets.SystemRandom shuffle, full deck reshuffled each draw, no repeats within a draw.
Images: promo_agg/tarot_img/<imagem> (Rider-Waite, ver LICENSE_E_FONTE.txt)."""
import json, os, secrets

_R = secrets.SystemRandom()

def _cards():
    p = os.path.join(os.path.dirname(__file__), "tarot_resumos.json")
    return json.load(open(p))

def draw(n):
    """Returns list of (cid, card_dict)."""
    deck = list(_cards().items())
    _R.shuffle(deck)
    return deck[:n]

def image_path(card):
    img = card.get("imagem")
    if not img:
        return None
    p = os.path.join(os.path.dirname(__file__), "tarot_img", img)
    return p if os.path.exists(p) else None
