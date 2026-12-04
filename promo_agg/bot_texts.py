"""Bot hub texts - BR exact texts from her messages, EN texts APPROVED by her as-is (47855695 "faz com oq tem", original confirmed by Main).
Uses HTML parse_mode tags: <s>quase</s> (47876260) requires parse_mode=HTML on send.
Message ids in comments. Living text: she keeps editing; update BOTH languages when she changes the BR final.
"""
# APROVADO pela Maitê em 2026-12-04 (58774701 "1. aprovei sim", confirmado em 58802674): todos os textos *_EN_DRAFT abaixo
# estao aprovados como estao. O sufixo _DRAFT e so o nome da variavel (mantido para nao quebrar imports); texto inalterado.


# ---- /start welcome (photo caption; photo = onsa+pantera, media/onsa_pantera.jpg) ----
# FINAL version 47912725 (her exact text, @ lines together, no duplicate plain welcome line per 47880322,
# <s>quase</s> per 47876260). EN mirrors the same structure (no "tap", <s>almost</s>).
WELCOME_BR = """｡°✩˖ bem vindo ao bot da onsa ˖✩°｡

@tigresalistrada é meu canal, onde posto <s>quase</s> todo conteúdo que produzo na internet
@xXonsinhapintadaXx é o grupo onde fico tagarelando sobre vários assuntos e também posto minhas comprinhas, reviews, curadoria de produtos, etc!
@promosdaonsa é onde posto promoções...

esse bot também tem funcionalidades especiais:

/onsaronrona você ativa <b>notificações</b> personalizadas, caso deixe canais e grupos silenciados
/onsinhaonline eu te mando uma lista das minhas <b>redes sociais</b> e sites
/tarot eu sorteio <b>cartas de tarot</b>
/ururu eu te mando uma foto do ururu e uma <b>meditação guiada</b>
/temis eu te mando uma foto da temis e sugestão de <b>vídeo do youtube</b>
/malu te mando uma foto da malu e um tópico interessante do <b>reddit</b>
/ratazano te mando uma <b>limpeza espiritual</b> de 21 dias"""

# EN DRAFT - my translation, PENDING her review (spec 47663318/47663724: same structure,
# gringo groups @onsinhadeals + @onsinhabargains instead of @promosdaonsa).
WELCOME_EN_DRAFT = """｡°✩˖ welcome to the onsa bot ˖✩°｡

@tigresalistrada is my channel, where i post <s>almost</s> all the content i make on the internet
@onsinhapintada is the group where i chat about all sorts of things and also post my purchases, reviews, product curation, etc!
@onsinhadeals is where i post us deals 🇺🇸
@onsinhabargains is where i post uk deals 🇬🇧

this bot also has special features:

/onsapurr you activate personalized <b>notifications</b>, in case you keep the channels and groups silenced
/socials i send you a list of my <b>social media</b> and websites
/tarot i draw <b>tarot cards</b> for you
/ururu i send you a photo of ururu and a <b>guided meditation</b>
/temis i send you a photo of temis and a <b>youtube video</b> suggestion
/malu i send you a photo of malu and an interesting <b>reddit</b> topic
/ratazano i send you a 21 day <b>spiritual cleanse</b>"""

# ---- toggles reversiveis (pedido dela 51985891 / 51986352: "so desativa", "dps a gnt volta") ----
# Religar: no Render, env DESCONTOS_ON=1 (comando /descontos + linha no /start + menu) e/ou WELCOME_HANDLES_ON=1 (linhas com @ no /start); redeploy.
import os as _os
DESCONTOS_ON = _os.environ.get("DESCONTOS_ON") == "1"
WELCOME_HANDLES_ON = _os.environ.get("WELCOME_HANDLES_ON") == "1"
WELCOME_BR_FULL, WELCOME_EN_FULL = WELCOME_BR, WELCOME_EN_DRAFT   # textos originais com @ (sem /descontos)
_DBR = '/descontos eu transformo links de marketplace (aliexpress, shopee, mercado livre, amazon, shein) em links com <b>desconto</b>, quando aplicável.'
_DEN = '/discounts i turn marketplace links (aliexpress, amazon, shein, etsy) into <b>discount</b> links, when applicable.'
def _build(full, dline):
    t = full
    if not WELCOME_HANDLES_ON:
        t = "\n".join(l for l in t.split("\n") if not l.startswith("@"))
        t = t.replace("\n\n\n", "\n\n")
    if DESCONTOS_ON:
        t = t.replace("funcionalidades especiais:\n\n", "funcionalidades especiais:\n\n" + dline + "\n").replace("special features:\n\n", "special features:\n\n" + dline + "\n")
    return t
WELCOME_BR = _build(WELCOME_BR_FULL, _DBR)
WELCOME_EN_DRAFT = _build(WELCOME_EN_FULL, _DEN)

# ---- /onsaronrona (exact texts, 47737101/47738685; delivered by the bot in the person's DM, 47739008) ----
ONSARONRONA_OPTIONS_BR = '<b>/single</b> vc recebe uma <b>notificação por dia</b>\n<b>/regular</b> vc recebe <b>3~5 notificações por dia</b>\n<b>/hot</b> vc recebe as melhores ofertas, todos os produtos acima de r$10 com mais de 30% de desconto, em relação ao comércio local\n<b>/all</b> vc recebe <b>todas as notificações</b>, inclusive as de posts silenciados nos grupos\n<b>/recap</b> vc recebe nossos <b>resumos semanais</b>\n<b>/custom</b> vc escolhe um <b>produto</b> e recebe notificação quando ele aparecer'
ONSARONRONA_REPLY_BR = {"single": "pronto, tuas notificações tão ativas: <b>uma por dia</b> ✨", "all": "pronto, tuas notificações tão ativas: <b>todas</b>, inclusive as de posts silenciados nos grupos ✨", "regular": "pronto, tuas notificações tão ativas: <b>3~5 por dia</b> ✨", "recap": "pronto, tuas notificações tão ativas: só nossos <b>resumos semanais</b> ✨"}
# EN DRAFTS pending her review
ONSARONRONA_OPTIONS_EN_DRAFT = '<b>/single</b> you get one <b>notification per day</b>\n<b>/regular</b> you get <b>3~5 notifications per day</b>\n<b>/hot</b> you get the best deals, all products over 10 with more than 30% off compared to local retail\n<b>/all</b> you get <b>all notifications</b>, including posts silenced in the groups\n<b>/recap</b> you get our <b>weekly recaps</b>\n<b>/custom</b> you pick a <b>product</b> and get a notification when it shows up'
ONSARONRONA_REPLY_EN_DRAFT = {"single": "done, your notifications are on: <b>one per day</b> ✨", "all": "done, your notifications are on: <b>all of them</b>, including posts silenced in the groups ✨", "regular": "done, your notifications are on: <b>3~5 per day</b> ✨", "recap": "done, your notifications are on: only our <b>weekly recaps</b> ✨"}

# ---- placeholders (content pending her, 47808538: photos/links of ururu, temis, malu owed "por hora") ----
# PLACEHOLDER_REPLY: my standby wording - flagged for her adjustment.
PLACEHOLDER_REPLY_BR = "em breve! 🐆"
PLACEHOLDER_REPLY_EN_DRAFT = "coming soon! 🐆"

# /descontos fallback when no converter is wired (Shopee API etc. pending) - my wording, flagged.
DESCONTOS_PROMPT_BR = "me manda o link do produto (aliexpress, shopee, mercado livre, amazon ou shein) que eu tento gerar o desconto 🐆"
DESCONTOS_UNAVAILABLE_BR = "em breve! 🐆"
DESCONTOS_PROMPT_EN_DRAFT = "send me the product link (aliexpress, amazon, shein or etsy) and i'll try to generate the discount 🐆"
DESCONTOS_UNAVAILABLE_EN_DRAFT = "coming soon! 🐆"

# ---- /customizado keyword subscriptions (48026073: menu option asks for a product; the person is
# subscribed to that keyword. My wording in her style - PENDING her review) ----
CUSTOMIZADO_ASK_BR = 'digite a palavra chave do produto\n\nexemplo: shampoo\n\n🐆'
CUSTOMIZADO_ASK_EN_DRAFT = 'type the product keyword\n\nexample: shampoo\n\n🐆'
CUSTOMIZADO_OK_BR = 'anotado! eu te aviso quando aparecer <b>{kw}</b>\n\npara cancelar, me envie /tirar {kw}\n\n🐆'
CUSTOMIZADO_OK_EN_DRAFT = "got it! i'll let you know when <b>{kw}</b> shows up\n\nto cancel, send me /remove {kw}\n\n🐆"
CUSTOMIZADO_REMOVED_BR = "pronto, tirei <b>{kw}</b> ✨"
CUSTOMIZADO_REMOVED_EN_DRAFT = "done, removed <b>{kw}</b> ✨"
CUSTOMIZADO_NONE_BR = "você não está inscrita nesse produto 🐆"
CUSTOMIZADO_NONE_EN_DRAFT = "you're not subscribed to that product 🐆"

# ---- /tarot (48278825; my drafts in her style - PENDING her review; reversed cards pending her ok) ----
TAROT_MENU_BR = "/1carta\n/3cartas\n/7cartas\n/simounao"
TAROT_MENU_EN_DRAFT = "/1card\n/3cards\n/7cards\n/yesorno"
TAROT_POS_BR = []
TAROT_POS_EN_DRAFT = []
TAROT_YESNO_BR = {True: "a resposta pende pra SIM ✨", False: "a resposta pende pra NÃO 🌑"}
TAROT_YESNO_EN_DRAFT = {True: "the answer leans YES ✨", False: "the answer leans NO 🌑"}

# regiao do bot EN (48925282): rascunho meu, aguardando ok dela
REGION_ASK_EN_DRAFT = "where are you? pick one so you only get deals from your group:\n/us united states 🇺🇸\n/uk united kingdom 🇬🇧"
REGION_SET_EN_DRAFT = {"US": "done, you'll get notifications from the us group 🇺🇸", "UK": "done, you'll get notifications from the uk group 🇬🇧"}

# confirmacao de modo: texto dela (49068453) com linha em branco entre paragrafos (49070304); 1a linha varia
_BODY_BR = "\n\n".join(["para recebê-las, o telegram precisa ter autorização para te notificar:",
    "nas configurações do teu celular, certifica-te de que o telegram está autorizado a te enviar notificações.",
    "caso as notificações estejam desativadas pelo próprio telegram, clique em \"adicionar exceção\" e selecione nosso bot.",
    "não enviaremos mensagens indesejadas, spam, nada que você não tenha solicitado.",
    "🐆 obrigada pela confiança"])
_BODY_EN = "\n\n".join(["to receive them, telegram needs to be allowed to notify you:",
    "in your phone settings, make sure telegram is allowed to send you notifications.",
    "if notifications are turned off by telegram itself, tap \"add exception\" and select our bot.",
    "we won't send unwanted messages, spam, nothing you didn't ask for.",
    "🐆 thank you for trusting us"])
ONSARONRONA_REPLY_BR = {k: f"pronto, tuas notificações estão ativas: {v} ✨\n\n" + _BODY_BR for k, v in
    {"single": "<b>uma por dia</b>", "regular": "<b>3~5 por dia</b>",
     "hot": "<b>melhores ofertas, todos os produtos acima de r$10 com mais de 30% de desconto, em relação ao comércio local</b>",
     "all": "<b>todas</b>, inclusive as de posts silenciados", "recap": "só nossos <b>resumos semanais</b>"}.items()}
ONSARONRONA_REPLY_EN_DRAFT = {k: f"done, your notifications are on: {v} ✨\n\n" + _BODY_EN for k, v in
    {"single": "<b>one per day</b>", "regular": "<b>3~5 per day</b>",
     "hot": "<b>best deals, all products over 10 with more than 30% off compared to local retail</b>",
     "all": "<b>all of them</b>, including silenced posts", "recap": "only our <b>weekly recaps</b>"}.items()}


# /descontos: frases embaixo do link de afiliado (49336502). "com desconto" so quando o conversor realmente aplicar desconto.
DESCONTOS_LINK_COM_DESCONTO_BR = "geramos um link especial para você já com o desconto aplicado"
DESCONTOS_LINK_SEM_DESCONTO_BR = "geramos um link especial para você, mas não conseguimos aplicar o desconto"
DESCONTOS_LINK_COM_DESCONTO_EN_DRAFT = "we generated a special link for you with the discount applied"
DESCONTOS_LINK_SEM_DESCONTO_EN_DRAFT = "we generated a special link for you, but we couldn't apply the discount"
