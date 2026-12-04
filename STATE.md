# onsabots: estado do sistema (para retomar)

Atualizado: 2026-12-03 ~02:00 GMT. Commit de referência: 0f7798a. Sem segredos neste arquivo.

## O que existe
- Dois bots Telegram num processo só (promo_agg/bot_hub.py), polling, no Render free: serviço srv-dc7t0d6c6qcc73di6kk0, https://onsabots.onrender.com. Sem auto-deploy: Manual Deploy > "Deploy latest commit" no dashboard, depois conferir "Your service is live" nos logs.
- @onsinhabot (BR, id 9224596195) e @onsinhasbot (EN, id 9074577004). Tokens no vault (logins "@onsinhabot" e "@onsinhasbot"), e no Render como BOT_TOKEN_BR / BOT_TOKEN_EN.
- Textos: promo_agg/bot_texts.py (mais strings inline em bot_hub.py). Edições dela chegam como "texto <id>" pela página de textos (File file-01M8VF1NMY21653SHWEP59B0ZW): aplicar exatamente como escrito, sem corrigir ortografia (erros são memes), decodificar &lt;b&gt; em <b>, manter placeholders. Regerar a página: python3 /downloads/gen_texts.py (fora do repo), file build + publish.
- Motor de notificações: promo_agg/notify_engine.py. Regional (cada pessoa só recebe do SEU grupo: BR, US ou UK). Modo regular dispara quando ela reage com 🔥 num post dos grupos (só reação do id dela conta). Entrega por copyMessage na DM, fallback texto+link. Limite de segurança 8 por dia por pessoa. Estado e assinaturas persistem na branch "state" do GitHub (restore no boot, push a cada 60 s se mudou).
- Bot EN: /onsapurr sempre pergunta região (/us ou /uk) e depois mostra o menu de modos; /us e /uk sempre mandam confirmação + menu.
- Menu lateral: start, onsaronrona (EN onsapurr), onsinhaonline (EN socials), tarot, ururu, temis, malu, ratazano; descrições em minúscula com U+200B na frente.
- Mercado Livre: no bot BR sim, no EN não (EN tem etsy, sem shopee).

## Flags (variáveis de ambiente no Render; mudar = Save + redeploy)
- NOTIFY_LIVE=1: LIGADO desde 2026-12-03 01:01 GMT (ok dela 51872136). Sem a flag, só os ids de teste dela recebem DM (5072451765 e 7880647130). Desligar = remover a variável. O motor só manda DM (não posta nos grupos). Assinantes hoje: só ela.
- DESCONTOS_ON: DESLIGADA. Desativa /descontos e /discounts (menu, linha no /start, handler). Religar: DESCONTOS_ON=1. O fluxo de links segue AFF_ENABLED (vazio = responde "em breve! 🐆" / "coming soon! 🐆").
- WELCOME_HANDLES_ON: DESLIGADA. Esconde as linhas com @ do /start (originais em WELCOME_BR_FULL / WELCOME_EN_FULL). Religar: WELCOME_HANDLES_ON=1.
- AFF_ENABLED (lista: amazon, shopee, aliexpress, shein, etsy): vazia. Credenciais: AMAZON_TAG_BR (padrão no código: maitww065-20), AMAZON_TAG_US, AMAZON_TAG_UK, SHOPEE_APP_ID/SECRET, ALIEXPRESS_APP_KEY/SECRET. Só o conversor Amazon é real (?tag=); Shopee, AliExpress, Shein e Etsy são stubs.

## Regras dela (resumo)
- Nada vai a grupos como final sem ok dela; sem criar contas nem gastar sem autorização. Posts dos grupos são silenciados; a notificação vai pela DM.
- Sem listas numeradas nem negrito/itálico extra; minúsculas; "i" minúsculo no EN.
- Ganchos gerados no estilo dela, nunca no dos canais de referência.
- Foco atual: BR (Amazon BR, Mercado Livre, Shopee, AliExpress, Shein BR). EN/US/UK e Etsy em segundo plano.

## Pendente
- Módulo de lista de produtos (ideia dela, 51951479 e 51953893): ela manda listas de produtos de marcas que escolheu; o sistema monitora promoção (Amazon etc.) ou escolhe o link de maior comissão, e posta AUTOMATICAMENTE nos grupos só para itens dessa lista, informando se há desconto ou não. Não construído; esperar a primeira lista (planilha: marca, produto, URL, tópico, preço-alvo opcional, programas aprovados).
- Mercado Livre: não há API pública. Gerador do portal (mercadolivre.com.br/afiliados/linkbuilder, etiqueta maitww) funciona logada com Google da conta dela, mas usa reCAPTCHA e sessão; não automatizado no bot.
- Credenciais de afiliado: Amazon US/UK, Shopee, AliExpress. Shein: Awin (US/UK), BR sem API conferida.
- Weekly /recap, lembrete automático nos grupos, ícone dos tópicos grow/jardinagem, anti-spam além do limite de 8/dia, medição do horário de pico (provisório 12-14h e 18-21h), engajamento.
- Dúvidas abertas: tópico "bazar" no BR; grupos privados; qual perfil trocar para @onsinhasbot.

## Textos em ingles
- Aprovados pela Maitê em 2026-12-04 (58774701, 58802674). As variaveis *_EN_DRAFT seguem com esse nome so por compatibilidade; texto inalterado.
