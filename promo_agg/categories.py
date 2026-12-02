"""Extensible category registry. Each category = one Telegram topic. Official list from her (2 Dec 2026), 19.
Keywords are PT + EN (BR/UK/US). Add or change niches with load_json() without code changes."""
import json
from dataclasses import dataclass, field

@dataclass
class Category:
    key: str
    topic_name: str
    emoji: str = "🔥"
    keywords: list = field(default_factory=list)
    hooks: list = field(default_factory=list)       # PT, original wording
    hooks_en: list = field(default_factory=list)    # EN placeholder, original wording
    topic_id: int = None                            # filled per group (see output.TOPIC_IDS)

REGISTRY = {}

def register(cat: Category):
    REGISTRY[cat.key] = cat

def load_json(path):
    for d in json.load(open(path)):
        register(Category(**d))

BR_TOPIC_IDS = {'mercado': 10, 'calcados': 13, 'domesticos': 14, 'farmacia': 15, 'moda': 16, 'pets': 17, 'camping': 18, 'carros': 19, 'eletronicos': 20, 'viagens': 21, 'unhas': 22, 'makes': 23, 'cosmeticos': 24, 'esotericos': 25, 'hobbies': 26, 'servicos': 27, 'livros': 28, 'acessorios': 29, 'esportes': 30}
BR_CHAT_ID = -1005612336690   # group 'promos da onsa', public @promosdaonsa (renamed from 'cupons da onsinha', her 47621305)
CONVERSA_BR_CHAT_ID = -1003446787229   # @xXonsinhapintadaXx (conversation group, BR)
CONVERSA_EN_CHAT_ID = -1005797059406   # @onsinhapintada (gringo mirror)
CONVERSA_EN_TOPIC_IDS = {"espiritual": 7, "compras": 8, "besteira": 9, "a pensar": 10, "beleza": 11, "cotidiano": 12, "kbsa": 13, "blogueirices": 14, "normie statements": 15, "finanças": 16, "makonha": 17}  # created via bot API 6:14 UTC, General excluded
CONVERSA_BR_TOPIC_IDS = {"espiritual": 4, "compras": 16, "besteira": 8, "a pensar": 1466, "beleza": 614, "cotidiano": 12, "kbsa": 3, "blogueirices": 1530, "normie statements": 492, "finanças": 10, "makonha": 6}  # read live in the UI by the Telegram agent, 6:14 UTC

US_CHAT_ID = -1005886852416   # group 'onsinha deals' (US), public @onsinhadeals
UK_CHAT_ID = -1005982292417   # group 'onsinha bargains' (UK), public @onsinhabargains
# Topic ids: mercado=4 in both groups (read live in the UI by the Telegram agent); the rest created via Bot API 2 Dec 2026 (bot @onsinhasbot, admin).
US_TOPIC_IDS = {'mercado': 4, 'calcados': 28, 'domesticos': 11, 'farmacia': 12, 'moda': 13, 'pets': 14, 'camping': 15, 'eletronicos': 16, 'carros': 17, 'viagens': 18, 'unhas': 19, 'makes': 20, 'cosmeticos': 21, 'esotericos': 22, 'hobbies': 23, 'servicos': 24, 'livros': 25, 'acessorios': 26, 'esportes': 27}
UK_TOPIC_IDS = {'mercado': 4, 'calcados': 25, 'domesticos': 10, 'farmacia': 11, 'moda': 12, 'pets': 13, 'camping': 14, 'eletronicos': 15, 'carros': 16, 'viagens': 17, 'unhas': 18, 'makes': 19, 'cosmeticos': 20, 'esotericos': 21, 'hobbies': 22, 'servicos': 23, 'livros': 24, 'acessorios': 26, 'esportes': 27}

_DATA = {
    'mercado': ('Mercado', '🛒',
        ['arroz', 'feijão', 'feijao', 'café', 'cafe', 'açúcar', 'acucar', 'óleo', 'oleo', 'leite', 'azeite', 'macarrão', 'macarrao', 'detergente', 'sabão', 'sabao', 'higiênico', 'higienico', 'amaciante', 'fralda', 'sabonete', 'grocery', 'groceries', 'supermarket', 'rice', 'coffee', 'milk', 'pasta', 'detergent', 'nappies', 'diapers', 'laundry', 'snacks', 'cereal', 'papel higiênico', 'papel higienico', 'creme dental', 'toilet paper'],
        ['A DESPENSA AGRADECE', 'ENCHE O CARRINHO SEM CHORAR', 'CONTA DO MERCADO RESPIRANDO ALIVIADA'],
        ['THE PANTRY SAYS THANK YOU', 'WEEKLY SHOP, LESS PAIN', 'STOCK UP WITHOUT THE SOB STORY']),
    'calcados': ('Calçados', '👟',
        ['tênis', 'tenis', 'sandália', 'sandalia', 'chinelo', 'bota', 'sapato', 'sapatênis', 'sapatenis', 'rasteirinha', 'chuteira', 'trainers', 'sneakers', 'shoes', 'boots', 'sandals', 'slippers', 'heels', 'loafers'],
        ['PISADA NOVA, PREÇO VELHO', 'OS PÉS AGRADECEM', 'CALÇADO BOM SEM PESAR NO BOLSO'],
        ['NEW STEPS, OLD PRICE', 'YOUR FEET WILL THANK YOU', 'GOOD SHOES, LIGHT WALLET']),
    'domesticos': ('Domésticos', '🏠',
        ['organizador', 'pote', 'utensílio', 'utensilio', 'lençol', 'lencol', 'toalha', 'decoração', 'decoracao', 'cesto', 'vaso', 'luminária', 'luminaria', 'fritadeira', 'liquidificador', 'panela', 'cozinha', 'gadget', 'sofá', 'sofa', 'tapete', 'cortina', 'espelho', 'kitchen', 'home', 'decor', 'organiser', 'organizer', 'blanket', 'towel', 'rug', 'curtain', 'cushion', 'storage', 'air fryer'],
        ['A CASA PEDIU E EU ACHEI', 'UTILIDADE QUE VOCÊ NEM SABIA QUE PRECISAVA', 'ACHADINHO PRA CASA'],
        ['THE HOUSE ASKED, WE FOUND', 'USEFUL AND CHEAP, RARE COMBO', 'HOME FIND OF THE DAY']),
    'farmacia': ('Farmácia', '💊',
        ['vitamina', 'remédio', 'remedio', 'medicamento', 'analgésico', 'analgesico', 'curativo', 'termômetro', 'termometro', 'colágeno', 'colageno', 'melatonina', 'probiótico', 'probiotico', 'ibuprofeno', 'vitamin', 'supplement', 'paracetamol', 'plaster', 'thermometer', 'collagen', 'melatonin', 'probiotic', 'pharmacy'],
        ['SAÚDE EM DIA COM DESCONTO', 'CUIDAR DE SI TAMBÉM É ECONOMIZAR', 'FARMÁCIA SEM SUSTO NA CONTA'],
        ['HEALTH IN CHECK, WALLET TOO', 'LOOK AFTER YOURSELF FOR LESS', 'PHARMACY RUN, SMALLER BILL']),
    'moda': ('Moda', '👗',
        ['camiseta', 'calça', 'calca', 'jaqueta', 'bermuda', 'vestido', 'blusa', 'cropped', 'saia', 'moletom', 'conjunto', 'lingerie', 'pijama', 'meia', 'cueca', 'short', 'jeans', 'casaco', 't-shirt', 'shirt', 'jacket', 'dress', 'hoodie', 'jumper', 'leggings', 'pyjamas', 'socks', 'coat'],
        ['O GUARDA-ROUPA PEDIU ARRUMAÇÃO', 'LOOK NOVO SEM ESTOURAR O CARTÃO', 'ESTILO COM PREÇO DE LIQUIDAÇÃO'],
        ['THE WARDROBE NEEDED THIS', 'NEW LOOK, OLD PRICE', 'STYLE WITHOUT THE STRETCH']),
    'pets': ('Pets', '🐾',
        ['ração', 'racao', 'pet', 'cachorro', 'cão', 'cao', 'gato', 'gatos', 'coleira', 'petisco', 'areia', 'sanitária', 'areia', 'sanitaria', 'arranhador', 'brinquedo', 'pet', 'aquário', 'aquario', 'dog', 'cat', 'puppy', 'kitten', 'leash', 'treats', 'litter', 'collar', 'pet', 'food'],
        ['O PET MERECE', 'PATINHA FELIZ, BOLSO TAMBÉM', 'MIMO PRO BICHINHO'],
        ['THE PET DESERVES IT', 'HAPPY PAWS, HAPPY WALLET', 'TREAT FOR THE FURRY ONE']),
    'camping': ('Camping', '⛺',
        ['barraca', 'camping', 'saco', 'dormir', 'lanterna', 'mochila', 'trilha', 'caiaque', 'pesca', 'fogareiro', 'cooler', 'isca', 'tent', 'headtorch', 'backpack', 'hiking', 'kayak', 'fishing', 'stove', 'camp'],
        ['RAIZ PRA QUEM CURTE MATO', 'AVENTURA NA MOCHILA, PREÇO NO CHÃO', 'BORA ACAMPAR SEM FALIR'],
        ['OUTDOORS FOR LESS', 'ADVENTURE IN THE BACKPACK', 'CAMP OUT, NOT BROKE']),
    'eletronicos': ('Eletrônicos', '📱',
        ['iphone', 'samsung', 'notebook', 'ps5', 'xbox', 'monitor', 'galaxy', 'macbook', 'fone', 'bluetooth', 'carregador', 'console', 'ssd', 'tablet', 'câmera', 'camera', 'headphones', 'charger', 'laptop', 'earbuds', 'smartwatch', 'router', 'keyboard', 'mouse', 'gaming'],
        ['TECNOLOGIA SEM VENDER O RIM', 'PRECINHO QUE NÃO SE VÊ TODO DIA', 'O UPGRADE QUE VOCÊ FINGIA NÃO QUERER'],
        ['BIG TECH, SMALLER BILL', 'YOUR WALLET CAN BREATHE', 'THE UPGRADE YOU PRETENDED NOT TO WANT']),
    'carros': ('Carros', '🚗',
        ['carro', 'automotivo', 'pneu', 'óleo', 'de', 'motor', 'oleo', 'de', 'motor', 'bateria', 'automotiva', 'calibrador', 'aspirador', 'automotivo', 'câmera', 'de', 'ré', 'camera', 'de', 're', 'capa', 'de', 'banco', 'som', 'automotivo', 'moto', 'capacete', 'cera', 'automotiva', 'car', 'tyre', 'tire', 'dash', 'cam', 'jump', 'starter', 'car', 'vacuum', 'seat', 'cover', 'wax', 'helmet', 'motorbike'],
        ['O CARRO AGRADECE', 'MANUTENÇÃO SEM DOR NO BOLSO', 'PRA QUEM AMA O QUATRO RODAS'],
        ['YOUR CAR WILL THANK YOU', 'MAINTENANCE WITHOUT THE PAIN', 'FOR THE DRIVER IN YOU']),
    'viagens': ('Viagens', '✈️',
        ['viagem', 'passagem', 'hotel', 'mala', 'de', 'viagem', 'mala', 'de', 'mão', 'mochila', 'de', 'viagem', 'organizador', 'de', 'mala', 'pacote', 'hospedagem', 'voo', 'adaptador', 'de', 'tomada', 'travesseiro', 'de', 'pescoço', 'travel', 'flight', 'hotel', 'luggage', 'suitcase', 'carry-on', 'packing', 'cubes', 'adapter', 'neck', 'pillow', 'holiday'],
        ['PRÓXIMA VIAGEM JÁ TEM CARA', 'MALA PRONTA, CARTEIRA TRANQUILA', 'BORA SAIR DA ROTINA'],
        ['NEXT TRIP LOOKS LIKE THIS', 'PACKED AND PAYING LESS', 'TIME TO ESCAPE THE ROUTINE']),
    'unhas': ('Unhas', '💅',
        ['esmalte', 'unhas', 'nails', 'manicure', 'pedicure', 'acrylic'],
        ['UNHA FEITA, CARTEIRA SALVA', 'MANICURE EM CASA SEM DRAMA', 'ESSE ESMALTE VALE O PREÇO'],
        ['NAILED IT, FOR LESS', 'MANI AT HOME, NO DRAMA', 'POLISH WORTH THE PRICE']),
    'makes': ('Makes', '💋',
        ['batom', 'base', 'rímel', 'rimel', 'sombra', 'paleta', 'corretivo', 'blush', 'iluminador', 'pó', 'compacto', 'po', 'compacto', 'delineador', 'gloss', 'máscara', 'de', 'cílios', 'mascara', 'de', 'cilios', 'pincel', 'de', 'maquiagem', 'maquiagem', 'makeup', 'lipstick', 'foundation', 'mascara', 'eyeshadow', 'palette', 'concealer', 'blusher', 'highlighter', 'eyeliner', 'lip', 'gloss', 'brush'],
        ['MAKE PERFEITA SEM FALIR', 'ESSA PALETA ENTRA NA BOLSA', 'ROSTO PRONTO, FATURA TRANQUILA'],
        ['FLAWLESS FACE, LIGHT WALLET', 'THIS PALETTE GOES IN THE BAG', 'MAKEUP RUN, SMALLER BILL']),
    'cosmeticos': ('Cosméticos', '💄',
        ['perfume', 'skincare', 'protetor', 'solar', 'hidratante', 'sérum', 'serum', 'creme', 'facial', 'shampoo', 'condicionador', 'cabelo', 'secador', 'chapinha', 'sabonete', 'facial', 'esfoliante', 'cosmético', 'cosmetico', 'colônia', 'colonia', 'desodorante', 'fragrance', 'moisturiser', 'moisturizer', 'sunscreen', 'haircare', 'hair', 'dryer', 'straightener', 'cleanser', 'exfoliator', 'body', 'lotion', 'cosmetics'],
        ['PELE AGRADECE, BOLSO TAMBÉM', 'AUTOCUIDADO COM DESCONTO', 'BELEZA SEM PESAR NA FATURA'],
        ['GLOW WITHOUT THE BILL', 'TREAT YOURSELF, PAY LESS', "SKINCARE THAT DOESN'T HURT"]),
    'esotericos': ('Esotéricos', '🔮',
        ['tarot', 'cristal', 'incenso', 'vela', 'ritual', 'baralho', 'oráculo', 'oraculo', 'astrologia', 'pedra', 'quartzo', 'amuleto', 'palo', 'crystal', 'incense', 'candle', 'oracle', 'deck', 'astrology', 'quartz', 'amulet', 'witchcraft', 'spiritual'],
        ['A ENERGIA PEDIU ESSE ACHADO', 'ATÉ O UNIVERSO CONSPIROU PRO DESCONTO', 'MÍSTICO NO BOLSO, PREÇO NA TERRA'],
        ['THE UNIVERSE SENT THIS DEAL', 'GOOD ENERGY, GOOD PRICE', 'MYSTIC VIBES, EARTHLY PRICE']),
    'hobbies': ('Hobbies', '🎨',
        ['tinta', 'pincel', 'tela', 'crochê', 'croche', 'tricô', 'trico', 'linha', 'agulha', 'bordado', 'quebra-cabeça', 'quebra', 'cabeça', 'lego', 'miniatura', 'colecionável', 'colecionavel', 'violão', 'violao', 'ukulele', 'artesanato', 'jogo', 'de', 'tabuleiro', 'board', 'game', 'puzzle', 'craft', 'knitting', 'crochet', 'yarn', 'paint', 'canvas', 'model', 'kit', 'guitar', 'hobby', 'sewing'],
        ['HOBBY NOVO, PREÇO VELHO', 'MÃOS À OBRA SEM FALIR', 'TEMPO LIVRE BEM INVESTIDO'],
        ['NEW HOBBY, OLD PRICE', 'HANDS-ON FOR LESS', 'FREE TIME WELL SPENT']),
    'servicos': ('Serviços', '🖨️',
        ['gráfica', 'grafica', 'impressão', 'impressao', 'impressão', 'impressao', 'adesivo', 'banner', 'panfleto', 'camiseta', 'printing', 'print', 'printing', 'stickers', 'flyers', 'banner', 'personalised', 'impressão 3d', 'impressao 3d', 'impressão 3 d', 'cartão de visita', 'cartao de visita', 'banner gráfica', 'banner grafica', 'serviço de impressão', 'servico de impressao', '3d printing', 'business cards', 'custom print'],
        ['SERVIÇO BOM COM DESCONTO', 'IMPRIMIU, ECONOMIZOU', 'PERSONALIZADO SEM SUSTO NA CONTA'],
        ['SERVICE DEAL ALERT', 'PRINTED AND SAVED', 'CUSTOM WITHOUT THE BILL SHOCK']),
    'livros': ('Livros', '📚',
        ['livro', 'livros', 'romance', 'mangá', 'manga', 'hq', 'quadrinhos', 'kindle', 'edição', 'edicao', 'livros', 'book', 'books', 'novel', 'hardcover', 'comic', 'ebook'],
        ['LEITURA BOA, PREÇO MELHOR', 'MAIS UM PRA PILHA DE LIVROS', 'ESSE VAI PRA ESTANTE'],
        ['GOOD READ, BETTER PRICE', 'ANOTHER ONE FOR THE TBR PILE', 'ONE FOR THE SHELF']),
    'acessorios': ('Acessórios', '👜',
        ['bolsa', 'mochila', 'carteira', 'relógio', 'relogio', 'óculos', 'oculos', 'colar', 'brinco', 'pulseira', 'anel', 'cinto', 'boné', 'bone', 'chapéu', 'chapeu', 'lenço', 'lenco', 'bijuteria', 'joia', 'mala', 'necessaire', 'handbag', 'purse', 'wallet', 'watch', 'sunglasses', 'necklace', 'earrings', 'bracelet', 'ring', 'belt', 'cap', 'hat', 'scarf', 'jewellery', 'jewelry', 'suitcase'],
        ['O TOQUE FINAL QUE FALTAVA', 'ACESSÓRIO BOM, PREÇO MELHOR', 'DETALHE QUE FAZ O LOOK'],
        ['THE FINISHING TOUCH', 'GOOD ACCESSORY, BETTER PRICE', 'THE DETAIL THAT MAKES THE LOOK']),
    'esportes': ('Esportes', '🏋️',
        ['creatina', 'whey', 'suplemento', 'academia', 'halter', 'bicicleta', 'corrida', 'yoga', 'treino', 'esteira', 'futebol', 'bola', 'natação', 'natacao', 'boxe', 'protein', 'creatine', 'dumbbell', 'treadmill', 'running', 'gym', 'fitness', 'football', 'cycling', 'swimming'],
        ['BORA TREINAR SEM FALIR', 'ESSE É PRA QUEM NÃO FALTA NO TREINO', 'CORPO EM AÇÃO, PREÇO EM QUEDA'],
        ['TRAIN HARD, PAY LESS', 'GYM BAG APPROVED', 'SWEAT NOW, SAVE NOW']),
}
# tokens from multi-word phrases that would match too broadly alone
_STOP = {'de', 'do', 'da', 'papel', 'dryer', 'bag', 'box', 'set', 'art', 'hair', 'first', 'aid', 'polish', 'sleeping', '3d', 'air',
         'fryer', 'facial', 'creme', 'nail', 'business', 'cards', 'custom', 'toilet', 'dental', 'santo', 'mapa', 'astral', 'visita',
         'cartão', 'cartao', 'som', 'smart', 'tv', 'bike', 'luva', 'capa', 'dura', 'hard', 'soft', 'gel', 'cabine', 'uv', 'alicate',
         'unha', 'lixa', 'torch', 'head', 'sound', 'caixa', 'lip', 'body', 'pet', 'food', 'car', 'seat', 'cover', 'dash', 'cam',
         'jump', 'starter', 'oil', 'óleo', 'oleo', 'motor', 'automotiva', 'automotivo', 'sanitária', 'sanitaria', 'mala', 'mão',
         'mao', 'viagem', 'pescoço', 'pescoco', 'travesseiro', 'organizador', 'pó', 'po', 'compacto', 'cílios', 'cilios',
         'tabuleiro', 'board', 'game', 'quebra', 'quebra-cabeça', 'model', 'kit', 'neck', 'pillow', 'packing', 'cubes', 'carry-on',
         'eye', 'liner', 'lotion', 'jogo', 'linha', 'tela', 'agulha', 'pacote', 'passagem', 'câmera', 'camera', 'ré', 're',
         'banco', 'ar', 'pneu'}
_PHRASES = {
    'servicos': ['impressão 3d', 'impressao 3d', 'cartão de visita', 'cartao de visita', 'banner gráfica', 'banner grafica',
                 'serviço de impressão', 'servico de impressao', '3d printing', 'business cards', 'custom print'],
    'mercado': ['matcha', 'chá', 'green tea', 'tea bags', 'papel higiênico', 'papel higienico', 'creme dental', 'toilet paper'],
    'domesticos': ['air fryer'],
    'pets': ['ração', 'racao', 'pet food', 'areia sanitária', 'areia sanitaria', 'cat litter'],
    'carros': ['óleo de motor', 'oleo de motor', 'bateria automotiva', 'aspirador automotivo', 'câmera de ré', 'camera de re',
               'capa de banco', 'som automotivo', 'car seat', 'dash cam', 'jump starter', 'car vacuum', 'seat cover', 'cadeirinha'],
    'viagens': ['mala de viagem', 'mala de mão', 'mala de mao', 'mochila de viagem', 'organizador de mala', 'adaptador de tomada',
                'travesseiro de pescoço', 'neck pillow', 'packing cubes', 'carry-on'],
    'makes': ['pó compacto', 'po compacto', 'máscara de cílios', 'mascara de cilios', 'pincel de maquiagem', 'lip gloss', 'eye liner'],
    'cosmeticos': ['protetor solar', 'creme facial', 'hair dryer', 'body lotion', 'sabonete facial'],
    'hobbies': ['cerâmica fria', 'ceramica fria', 'kit de bordado', 'kit de tricô', 'kit de trico', 'kit de crochê', 'kit de croche',
                'máquina de tricô', 'maquina de trico', 'kit matcha', 'kit de chá', 'kit de cha', 'matcha kit', 'tea kit', 'quebra-cabeça', 'quebra cabeça', 'jogo de tabuleiro', 'board game', 'model kit'],
    'eletronicos': ['smart tv', 'caixa de som', 'smart watch'],
}
for _k, (_t, _e, _kw, _h, _he) in _DATA.items():
    _words = [w for w in _kw if w not in _STOP] + _PHRASES.get(_k, [])
    register(Category(_k, _t, _e, _words, _h, _he, BR_TOPIC_IDS.get(_k)))
DEFAULT_KEY = 'domesticos'
