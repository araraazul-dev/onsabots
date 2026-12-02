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

esse bot também tem algumas

funcionalidades especiais:

<b>/descontos</b> eu transformo links de marketplace (aliexpress, shopee, mercado livre, amazon) em links com desconto, quando aplicável.
<b>/onsaronrona</b> você ativa notificações personalizadas, caso deixe canais e grupos silenciados
<b>/onsinhaonline</b> eu te mando uma lista das minhas redes sociais e sites
<b>/ururu</b> eu te mando uma foto do ururu e uma meditação guiada
<b>/temis</b> eu te mando uma foto da temis e sugestão de vídeo do youtube
<b>/malu</b> te mando uma foto da malu e um tópico interessante do reddit
<b>/ratazano</b> te mando uma limpeza espiritual de 21 dias"""

# EN DRAFT - my translation, PENDING her review (spec 47663318/47663724: same structure,
# gringo groups @onsinhadeals + @onsinhabargains instead of @promosdaonsa).
WELCOME_EN_DRAFT = """｡°✩˖ welcome to the onsa bot ˖✩°｡

@tigresalistrada is my channel, where I post <s>almost</s> all the content I make on the internet
@onsinhapintada is the group where I chat about all sorts of things and also post my purchases, reviews, product curation, etc!
@onsinhadeals and @onsinhabargains are where I post deals...

this bot also has some

special features:

<b>/descontos</b> I turn marketplace links (aliexpress, shopee, mercado livre, amazon) into discount links, when applicable.
<b>/onsaronrona</b> you activate personalized notifications, in case you keep the channels and groups silenced
<b>/onsinhaonline</b> I send you a list of my social networks and sites
<b>/ururu</b> I send you a photo of ururu and a guided meditation
<b>/temis</b> I send you a photo of temis and a youtube video suggestion
<b>/malu</b> I send you a photo of malu and an interesting reddit topic
<b>/ratazano</b> I send you a 21-day spiritual cleanse"""

# ---- /onsaronrona (exact texts, 47737101/47738685; delivered by the bot in the person's DM, 47739008) ----
ONSARONRONA_OPTIONS_BR = "<b>/single</b> vc recebe apenas uma <b>notificação por dia</b>\n<b>/regular</b> vc recebe <b>3~5 notificações por dia</b>\n<b>/all</b> vc recebe <b>todas as notificações</b>, inclusive as de posts silenciados nos grupos\n<b>/recap</b> vc recebe apenas nossos <b>resumos semanais</b>\n<b>/customizado</b> vc escolhe um <b>produto</b> e recebe notificação quando ele aparecer"
ONSARONRONA_REPLY_BR = {"single": "vc recebe apenas uma notificação por dia", "all": "vc ativa todas as notificações, inclusive as de posts silenciados nos grupos", "regular": "vc recebe 3~5 notificações por dia", "recap": "vc recebe apenas nossos resumos semanais"}
# EN DRAFTS pending her review
ONSARONRONA_OPTIONS_EN_DRAFT = "<b>/single</b> you get only <b>one notification per day</b>\n<b>/regular</b> you get <b>3~5 notifications per day</b>\n<b>/all</b> you get <b>all notifications</b>, including posts silenced in the groups\n<b>/recap</b> you get only our <b>weekly recaps</b>\n<b>/custom</b> you pick a <b>product</b> and get a notification when it shows up"
ONSARONRONA_REPLY_EN_DRAFT = {"single": "you get only one notification per day", "all": "you get all notifications, including posts silenced in the groups", "regular": "you get 3~5 notifications per day", "recap": "you get only our weekly recaps"}

# ---- placeholders (content pending her, 47808538: photos/links of ururu, temis, malu owed "por hora") ----
# PLACEHOLDER_REPLY: my standby wording - flagged for her adjustment.
PLACEHOLDER_REPLY_BR = "em breve! 🐆"
PLACEHOLDER_REPLY_EN_DRAFT = "coming soon! 🐆"

# /descontos fallback when no converter is wired (Shopee API etc. pending) - my wording, flagged.
DESCONTOS_PROMPT_BR = "me manda o link do produto (aliexpress, shopee, mercado livre ou amazon) que eu tento gerar o desconto 🐆"
DESCONTOS_UNAVAILABLE_BR = "ainda não consigo gerar desconto pra esse link 🥲 me manda outro ou tenta de novo mais tarde"
DESCONTOS_PROMPT_EN_DRAFT = "send me the product link (aliexpress, shopee, mercado livre or amazon) and I'll try to generate the discount 🐆"
DESCONTOS_UNAVAILABLE_EN_DRAFT = "I can't generate a discount for that link yet 🥲 send me another one or try again later"

# ---- /customizado keyword subscriptions (48026073: menu option asks for a product; the person is
# subscribed to that keyword. My wording in her style - PENDING her review) ----
CUSTOMIZADO_ASK_BR = "agora envie qual produto te interessa"
CUSTOMIZADO_ASK_EN_DRAFT = "now send me which product you're interested in"
CUSTOMIZADO_OK_BR = "anotado! eu te aviso quando aparecer <b>{kw}</b> 🐆\npra parar de receber, é só me mandar /tirar {kw}"
CUSTOMIZADO_OK_EN_DRAFT = "got it! I'll let you know when <b>{kw}</b> shows up 🐆\nto stop, just send /remove {kw}"
CUSTOMIZADO_REMOVED_BR = "pronto, tirei <b>{kw}</b> ✨"
CUSTOMIZADO_REMOVED_EN_DRAFT = "done, removed <b>{kw}</b> ✨"
CUSTOMIZADO_NONE_BR = "tu não tava inscrita nesse produto 🐆"
CUSTOMIZADO_NONE_EN_DRAFT = "you weren't subscribed to that product 🐆"
