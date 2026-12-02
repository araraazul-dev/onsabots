"""Bot hub texts - BR exact texts from her messages, EN texts APPROVED by her as-is (47855695 "faz com oq tem", original confirmed by Main).
Uses HTML parse_mode tags: <s>quase</s> (47876260) requires parse_mode=HTML on send.
Message ids in comments. Living text: she keeps editing; update BOTH languages when she changes the BR final.
"""

# ---- /start welcome (photo caption; photo = onsa+pantera, media/onsa_pantera.jpg) ----
# FINAL version 47912725 (her exact text, @ lines together, no duplicate plain welcome line per 47880322,
# <s>quase</s> per 47876260). EN mirrors the same structure (no "tap", <s>almost</s>).
WELCOME_BR = """｡°✩˖ bem vindo ao bot da onsa ˖✩°｡

@tigresalistrada é meu canal, onde posto <s>quase</s> todo conteúdo que produzo na internet
@xXonsinhapintadaXx é o grupo onde fico tagarelando sobre vários assuntos e também posto minhas comprinhas, reviews, curadoria de produtos, etc!
@promosdaonsa é onde posto promoções...

esse bot também tem algumas funcionalidades especiais:

/descontos, eu transformo links de marketplace (aliexpress, shopee, mercado livre, amazon) em links com desconto, quando aplicável.
/onsaronrona você ativa notificações personalizadas, caso deixe canais e grupos silenciados
/onsinhaonline eu te mando uma lista das minhas redes sociais e sites
/ururu eu te mando uma foto do ururu e uma meditação guiada
/temis eu te mando uma foto da temis e sugestão de vídeo do youtube
/malu te mando uma foto da malu e um tópico interessante do reddit
/ratazano te mando uma limpeza espiritual de 21 dias"""

# EN DRAFT - my translation, PENDING her review (spec 47663318/47663724: same structure,
# gringo groups @onsinhadeals + @onsinhabargains instead of @promosdaonsa).
WELCOME_EN_DRAFT = """｡°✩˖ welcome to the onsa bot ˖✩°｡

@tigresalistrada is my channel, where I post <s>almost</s> all the content I make on the internet
@onsinhapintada is the group where I chat about all sorts of things and also post my purchases, reviews, product curation, etc!
@onsinhadeals and @onsinhabargains are where I post deals...

this bot also has some special features:

/descontos, I turn marketplace links (aliexpress, shopee, mercado livre, amazon) into discount links, when applicable.
/onsaronrona you activate personalized notifications, in case you keep the channels and groups silenced
/onsinhaonline I send you a list of my social networks and sites
/ururu I send you a photo of ururu and a guided meditation
/temis I send you a photo of temis and a youtube video suggestion
/malu I send you a photo of malu and an interesting reddit topic
/ratazano I send you a 21-day spiritual cleanse"""

# ---- /onsaronrona (exact texts, 47737101/47738685; delivered by the bot in the person's DM, 47739008) ----
ONSARONRONA_OPTIONS_BR = "/single vc recebe apenas uma notificação por dia\n\n/all vc ativa todas as notificações, geralmente 3~5 por dia\n\n/recap vc recebe apenas nossos resumos semanais"
ONSARONRONA_REPLY_BR = {"single": "vc recebe apenas uma notificação por dia", "all": "vc ativa todas as notificações, geralmente 3~5 por dia", "recap": "vc recebe apenas nossos resumos semanais"}
# EN DRAFTS pending her review
ONSARONRONA_OPTIONS_EN_DRAFT = "/single you get only one notification per day\n\n/all you activate all notifications, usually 3~5 per day\n\n/recap you get only our weekly recaps"
ONSARONRONA_REPLY_EN_DRAFT = {"single": "you get only one notification per day", "all": "you activate all notifications, usually 3~5 per day", "recap": "you get only our weekly recaps"}

# ---- placeholders (content pending her, 47808538: photos/links of ururu, temis, malu owed "por hora") ----
# PLACEHOLDER_REPLY: my standby wording - flagged for her adjustment.
PLACEHOLDER_REPLY_BR = "em breve! 🐆"
PLACEHOLDER_REPLY_EN_DRAFT = "coming soon! 🐆"

# /descontos fallback when no converter is wired (Shopee API etc. pending) - my wording, flagged.
DESCONTOS_PROMPT_BR = "me manda o link do produto (aliexpress, shopee, mercado livre ou amazon) que eu tento gerar o desconto 🐆"
DESCONTOS_UNAVAILABLE_BR = "ainda não consigo gerar desconto pra esse link 🥲 me manda outro ou tenta de novo mais tarde"
DESCONTOS_PROMPT_EN_DRAFT = "send me the product link (aliexpress, shopee, mercado livre or amazon) and I'll try to generate the discount 🐆"
DESCONTOS_UNAVAILABLE_EN_DRAFT = "I can't generate a discount for that link yet 🥲 send me another one or try again later"
