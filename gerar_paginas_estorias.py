# -*- coding: utf-8 -*-
# =============================================================================
# gerar_paginas_estorias.py — Na Mesma Estória (SameSTORY)
#
# O QUE ESTE SCRIPT FAZ (em palavras simples):
#   Ele lê a lista de estórias do app (o catalog.json e as novas, que chegam
#   pela nuvem: agendadas ou já no ar — D-UNI-13) e, para cada estória,
#   fabrica 8 pequenas páginas de internet — uma por idioma — com a capa,
#   o título e a descrição já escritos. Também copia a imagem da capa.
#
#   Onde cada página vai parar (D-SITE-5):
#       português (Brasil)   → e/<id>/index.html        (samestoryapp.com/e/<id>/)
#       português (Portugal) → e/<id>/pt-pt/index.html  (D-SITE-9)
#       inglês               → e/<id>/en/index.html     (samestoryapp.com/e/<id>/en/)
#       ... e assim por diante: es, it, de, fr, nl
#
#   O endereço em português é o que o app compartilha e o que vai nos QR
#   das folhas de colorir: ele NUNCA muda. Quem chega nele vindo de fora
#   (WhatsApp, QR, app) é levado sozinho para o idioma do navegador; fora
#   dos 8, para o inglês (D-SITE-9). Robôs de busca não são levados.
#
#   Por que uma página por idioma e não uma que troca o idioma? Porque o Google lê o
#   texto que já vem escrito na página. Com uma página só, ele via um
#   idioma no título e outro no texto, e as outras línguas nem existiam
#   para ele.
#
#   O botão "Baixar no Google Play" carrega um "bilhetinho" (o referrer)
#   dizendo QUAL estória trouxe a pessoa. O formato dele nunca muda
#   (D-LINK-5) e é o mesmo nas 8 versões.
#
# COMO RODAR (no Terminal do Mac, dentro da pasta do site):
#   python3 gerar_paginas_estorias.py
#   Depois rode também o gerar_home.py: ele monta a página principal com
#   as capas e refaz o sitemap.xml com as 8 versões de cada estória.
#
# É IDEMPOTENTE: pode rodar quantas vezes quiser; ele sempre refaz as páginas
# a partir do catálogo atual. Estória nova no catálogo = rodar de novo.
# =============================================================================

import shutil        # para copiar as imagens de capa
import html          # para "escapar" textos (evita que aspas quebrem o HTML)
from pathlib import Path  # jeito moderno de lidar com caminhos de pasta

# -----------------------------------------------------------------------------
# BLOCO 1 — CONFIGURAÇÃO (os únicos caminhos que você talvez precise ajustar)
# -----------------------------------------------------------------------------

# Onde está o projeto Flutter no seu computador:
PROJETO = Path.home() / "projetos" / "Same-STORY"

# De onde o script LÊ:
CAMINHO_CATALOG = PROJETO / "assets" / "data" / "catalog.json"
PASTA_ESTORIAS = PROJETO / "assets" / "stories"   # aqui moram as capas

# Para onde o script ESCREVE: a pasta "e/" do próprio site.
# O git é a rede de segurança: "git diff" mostra o que mudou antes de publicar.
PASTA_SAIDA = Path(__file__).parent / "e"

# Endereço público do site (usado nos links e na prévia do WhatsApp):
DOMINIO = "https://samestoryapp.com"

# Os endereços das lojas e a chave do lançamento moram num lugar só: o topo
# do gerar_home.py (D-SITE-8). Aqui eles são IMPORTADOS, nunca copiados:
#   LINK_PLAY_BASE ... o endereço do app na Play Store (sem bilhete)
#   LINK_APP_STORE ... o endereço na App Store (vazio = sem botão da Apple)
#   APP_PUBLICADO .... False = página igual à de antes do lançamento
# O texto do botão da App Store também vem de lá (TEXTOS_HOME), nos 8 idiomas.
from gerar_home import (LINK_PLAY as LINK_PLAY_BASE, LINK_APP_STORE, APP_PUBLICADO,
                        TEXTOS as TEXTOS_HOME, idioma_na_play)
# A pasta de cada idioma ("" no Brasil, "pt-pt" em Portugal, "en"...) e os
# dois scripts do idioma pelo navegador também vêm de lá (D-SITE-9), para
# as páginas de estória e a principal seguirem exatamente a mesma regra.
from gerar_home import PASTA, script_porta_de_entrada, SCRIPT_LEMBRAR_IDIOMA
# As estórias agendadas, os textos do "em breve" e o script que apaga o
# selo no dia (D-SITE-10) também moram lá: uma tabela só para o site todo.
from gerar_home import (EM_BREVE, TEXTOS_EM_BREVE, SCRIPT_EM_BREVE,
                        data_no_idioma, hora_da_liberacao_utc)
# Quais estórias têm página: as do catalog.json e as novas, que só existem
# na nuvem, desde que agendadas ou no ar (D-UNI-13).
from gerar_home import carregar_estorias

# O "bilhetinho" (referrer) com o id da estória. O formato NUNCA muda (D-LINK-5).
# O %3D e %26 são a forma "codificada" de = e & dentro de um link — obrigatório
# para o bilhetinho sobreviver à viagem até a Play Store.
BILHETE_ESTORIA = (
    "&referrer=utm_source%3Dsamestoryapp%26utm_medium%3Dstory_page"
    "%26utm_content%3D{id_estoria}"
)


def link_play_da_estoria(id_estoria, cod):
    """O endereço do botão da Play nesta estória.
    Antes do lançamento: exatamente o de sempre (Play + bilhete).
    Depois (APP_PUBLICADO = True): ganha também o idioma da página (&hl=),
    para a ficha da loja abrir na mesma língua. O bilhete não muda."""
    idioma = f"&hl={idioma_na_play(cod)}" if APP_PUBLICADO else ""
    return LINK_PLAY_BASE + idioma + BILHETE_ESTORIA.format(id_estoria=id_estoria)

# Os 8 idiomas do site. Cada linha diz: código, sufixo usado no catalog.json,
# bandeirinha, arquivo da política de privacidade nesse idioma, o código de
# idioma que o Google entende, o "locale" da prévia do WhatsApp e o nome do
# idioma escrito nele mesmo (para quem usa leitor de tela).
IDIOMAS = [
    # (código, sufixo, bandeira, política, idioma p/ Google, locale, nome)
    ("pt", "",    "🇧🇷", "privacidade.html",         "pt-BR", "pt_BR", "Português (Brasil)"),
    # Portugal (D-SITE-9): a política ainda é a do Brasil (não há versão própria).
    ("pt_PT", "_pt_PT", "🇵🇹", "privacidade.html",   "pt-PT", "pt_PT", "Português (Portugal)"),
    ("en", "_en", "🇺🇸", "privacy.html",             "en",    "en_US", "English"),
    ("es", "_es", "🇪🇸", "privacidad.html",          "es",    "es_ES", "Español"),
    ("it", "_it", "🇮🇹", "informativa-privacy.html", "it",    "it_IT", "Italiano"),
    ("de", "_de", "🇩🇪", "datenschutz.html",         "de",    "de_DE", "Deutsch"),
    ("fr", "_fr", "🇫🇷", "confidentialite.html",     "fr",    "fr_FR", "Français"),
    ("nl", "_nl", "🇳🇱", "privacybeleid.html",       "nl",    "nl_NL", "Nederlands"),
]

# Textos fixos da página em cada idioma (nome do app, frase de efeito, botão
# e a explicação de uma linha do que o app faz).
TEXTOS_UI = {
    "pt": {
        "app": "SameSTORY",
        "tagline": "Ler juntos, mesmo distantes.",
        "botao": "Baixar no Google Play",
        "como": "Você lê em voz alta no seu aparelho e seu filho acompanha as imagens no dele — mesmo à distância.",
        "politica": "Política de privacidade",
        "parte_de": "Parte {p} de {t}",
        "gratis": "Grátis",
        "inicio": "Conheça o SameSTORY",
        "home": "/",
        "marca": "Na Mesma Estória",   # o nome do app em português, no título da aba
        "idiomas": "Idioma",
    },
    # Português de Portugal (D-SITE-9): vocabulário do app_pt_PT.arb.
    "pt_PT": {
        "app": "SameSTORY",
        "tagline": "Ler juntos, mesmo à distância.",
        "botao": "Disponível no Google Play",
        "como": "Lê em voz alta no seu aparelho e o seu filho acompanha as imagens no dele — mesmo à distância.",
        "politica": "Política de privacidade",
        "parte_de": "Parte {p} de {t}",
        "gratis": "Grátis",
        "inicio": "Conheça o SameSTORY",
        "home": "/pt-pt/",
        "marca": "Na Mesma Estória",   # a marca não muda (D-INT-8)
        "idiomas": "Idioma",
    },
    "en": {
        "app": "SameSTORY",
        "tagline": "Reading together, even apart.",
        "botao": "Get it on Google Play",
        "como": "You read aloud on your device while your child follows the pictures on theirs — even from far away.",
        "politica": "Privacy policy",
        "parte_de": "Part {p} of {t}",
        "gratis": "Free",
        "inicio": "Discover SameSTORY",
        "home": "/en/",
        "marca": "SameSTORY",
        "idiomas": "Language",
    },
    "es": {
        "app": "SameSTORY",
        "tagline": "Leer juntos, aunque estén lejos.",
        "botao": "Descargar en Google Play",
        "como": "Tú lees en voz alta en tu dispositivo y tu hijo sigue las imágenes en el suyo, incluso a distancia.",
        "politica": "Política de privacidad",
        "parte_de": "Parte {p} de {t}",
        "gratis": "Gratis",
        "inicio": "Conoce SameSTORY",
        "home": "/es/",
        "marca": "SameSTORY",
        "idiomas": "Idioma",
    },
    "it": {
        "app": "SameSTORY",
        "tagline": "Leggere insieme, anche lontani.",
        "botao": "Scarica su Google Play",
        "como": "Tu leggi ad alta voce sul tuo dispositivo e tuo figlio segue le immagini sul suo, anche a distanza.",
        "politica": "Informativa sulla privacy",
        "parte_de": "Parte {p} di {t}",
        "gratis": "Gratis",
        "inicio": "Scopri SameSTORY",
        "home": "/it/",
        "marca": "SameSTORY",
        "idiomas": "Lingua",
    },
    "de": {
        "app": "SameSTORY",
        "tagline": "Gemeinsam lesen, auch aus der Ferne.",
        "botao": "Bei Google Play laden",
        "como": "Du liest auf deinem Gerät laut vor und dein Kind folgt den Bildern auf seinem — auch aus der Ferne.",
        "politica": "Datenschutzerklärung",
        "parte_de": "Teil {p} von {t}",
        "gratis": "Kostenlos",
        "inicio": "SameSTORY entdecken",
        "home": "/de/",
        "marca": "SameSTORY",
        "idiomas": "Sprache",
    },
    "fr": {
        "app": "SameSTORY",
        "tagline": "Lire ensemble, même à distance.",
        "botao": "Télécharger sur Google Play",
        "como": "Vous lisez à voix haute sur votre appareil et votre enfant suit les images sur le sien — même à distance.",
        "politica": "Politique de confidentialité",
        "parte_de": "Partie {p} sur {t}",
        "gratis": "Gratuit",
        "inicio": "Découvrir SameSTORY",
        "home": "/fr/",
        "marca": "SameSTORY",
        "idiomas": "Langue",
    },
    "nl": {
        "app": "SameSTORY",
        "tagline": "Samen lezen, ook op afstand.",
        "botao": "Downloaden in Google Play",
        "como": "Jij leest hardop voor op jouw apparaat en je kind volgt de plaatjes op het zijne — ook op afstand.",
        "politica": "Privacybeleid",
        "parte_de": "Deel {p} van {t}",
        "gratis": "Gratis",
        "inicio": "Ontdek SameSTORY",
        "home": "/nl/",
        "marca": "SameSTORY",
        "idiomas": "Taal",
    },
}

# -----------------------------------------------------------------------------
# BLOCO 2 — O MOLDE DA PÁGINA (o HTML)
#
# Pense nisto como uma "forma de bolo": um texto grande com lacunas marcadas
# assim: __LACUNA__. O script preenche as lacunas com os dados de cada estória,
# uma vez para cada idioma. As cores são as da marca (Bege, Azul Noite, Verde
# Pai) e a fonte é a Nunito, a mesma do app — para a página parecer "da família".
# -----------------------------------------------------------------------------

MOLDE_HTML = """<!DOCTYPE html>
<!-- Gerado pelo gerar_paginas_estorias.py (D-SITE-5). Não edite à mão. -->
<html lang="__HTML_LANG__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITULO__ · __MARCA__</title>
<meta name="description" content="__DESC_CURTA__">

<!-- O endereço "oficial" desta página e as versões dela nos outros idiomas.
     É assim que o Google sabe qual mostrar para quem busca em cada língua. -->
<link rel="canonical" href="__URL__">
__HREFLANG__
__IR_PARA_O_IDIOMA__
<!-- Estas linhas "og:" controlam a PRÉVIA que aparece quando alguém
     compartilha este link no WhatsApp: título, texto e a imagem da capa. -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="SameSTORY">
<meta property="og:locale" content="__OG_LOCALE__">
<meta property="og:url" content="__URL__">
<meta property="og:title" content="__TITULO__ · __MARCA__">
<meta property="og:description" content="__DESC_CURTA__">
<meta property="og:image" content="__URL_CAPA__">
<link rel="icon" href="/favicon.png" type="image/png">

<!-- Carrega a fonte Nunito (a mesma do app) direto do Google. -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;700;800&display=swap" rel="stylesheet">

<style>
/* ===== Aparência da página (cores da marca) ===== */
:root{
  --bege:#FAF4EE;        /* fundo claro do app */
  --azul-noite:#1B2D4F;  /* azul das telas do filho */
  --verde-pai:#1A7A5E;   /* verde dos botões do Reader */
  --dourado:#D4A340;     /* dourado: só para venda (CLAUDE.md §5) */
}
*{margin:0;padding:0;box-sizing:border-box}
body{
  font-family:'Nunito',sans-serif;
  background:var(--bege);
  color:var(--azul-noite);
  min-height:100vh;
  display:flex;flex-direction:column;align-items:center;
}

/* Faixa azul-noite no topo, com estrelinhas — eco da Tela de Boa Noite */
.ceu{
  width:100%;
  background:
    radial-gradient(1.5px 1.5px at 20% 35%, #fff 50%, transparent 51%),
    radial-gradient(1.5px 1.5px at 65% 20%, #fff 50%, transparent 51%),
    radial-gradient(1px 1px at 85% 60%, #ffffffAA 50%, transparent 51%),
    radial-gradient(1px 1px at 40% 70%, #ffffffAA 50%, transparent 51%),
    linear-gradient(180deg, #12203C 0%, var(--azul-noite) 100%);
  color:#fff;
  text-align:center;
  padding:26px 16px 60px;
}
.ceu .app{font-weight:800;font-size:1.15rem;letter-spacing:.02em}
.ceu .tagline{opacity:.85;font-size:.9rem;margin-top:4px}

/* Bandeiras para trocar de idioma: cada uma é um link para a outra versão */
.bandeiras{margin-top:14px;display:flex;justify-content:center;flex-wrap:wrap;gap:2px}
.bandeiras a{
  font-size:1.35rem;text-decoration:none;line-height:1;
  min-width:44px;min-height:44px;display:inline-flex;align-items:center;justify-content:center;
  border-radius:8px;
  filter:grayscale(.55) opacity(.7);          /* apagadinha quando não é a atual */
  transition:filter .15s, transform .15s;
}
.bandeiras a.ativa{filter:none;transform:scale(1.18)}  /* acesa na versão atual */

/* Cartão principal, "flutuando" sobre a faixa azul */
.cartao{
  width:min(92%,430px);
  background:#fff;
  border-radius:22px;
  box-shadow:0 8px 30px rgba(27,45,79,.14);
  margin:-40px auto 32px;   /* margem negativa = sobe e invade a faixa azul */
  overflow:hidden;
}
.cartao img.capa{width:100%;height:auto;display:block;aspect-ratio:1/1;object-fit:cover}
.conteudo{padding:22px 24px 26px}
h1{font-size:1.45rem;font-weight:800;line-height:1.25}
/* Selo verde "Grátis", só nas estórias gratuitas (D-SITE-4);
   "Parte 1 de 3", só em estória dividida de verdade (D-CONT-3). */
.selos{margin-bottom:8px}
.selo{display:inline-block;color:#fff;font-size:.72rem;font-weight:800;
  padding:3px 10px;border-radius:999px;letter-spacing:.03em;margin-right:4px}
.selo-gratis{background:var(--verde-pai)}
.selo-parte{background:var(--azul-noite)}

.descricao{margin-top:12px;font-size:.98rem;line-height:1.55;white-space:pre-line}
.como{margin-top:16px;font-size:.86rem;line-height:1.5;opacity:.75}

/* Botão verde da Play Store */
.botao-play{
  display:block;text-align:center;text-decoration:none;
  background:var(--verde-pai);color:#fff;font-weight:800;font-size:1.02rem;
  padding:15px 18px;border-radius:999px;margin-top:20px;
  box-shadow:0 4px 14px rgba(26,122,94,.35);
}
.botao-play:active{transform:scale(.98)}

footer{padding:0 16px 28px;font-size:.8rem;opacity:.65}
footer a{color:var(--azul-noite)}
@media (prefers-reduced-motion: reduce){ *{transition:none!important} }
</style>
</head>
<body>

<!-- Faixa azul do topo: nome do app + frase + bandeiras -->
<header class="ceu">
  <div class="app">__APP__</div>
  <div class="tagline">__TAGLINE__</div>
  <nav class="bandeiras" aria-label="__ROTULO_IDIOMAS__">
__BANDEIRAS__
  </nav>
</header>

<!-- Cartão com capa, título, descrição e botão -->
<main class="cartao">
  <img class="capa" src="/e/__ID__/cover.webp" alt="__TITULO__" width="1024" height="1024">
  <div class="conteudo">
__SELOS__
    <h1>__TITULO__</h1>__CHEGA_EM__
    <p class="descricao">__DESCRICAO__</p>
    <p class="como">__COMO__</p>
    <a class="botao-play" href="__LINK_PLAY__">__BOTAO__</a>__BOTAO_APPLE__
  </div>
</main>

<footer><a href="__HOME__">__INICIO__</a> · <a href="/__POLITICA_ARQ__">__POLITICA__</a></footer>
__LEMBRAR_IDIOMA__
</body>
</html>
"""

# O script de "ir para o idioma" e o de "lembrar a escolha" moram no
# gerar_home.py (D-SITE-9) e são importados lá em cima.

# -----------------------------------------------------------------------------
# BLOCO 3 — FUNÇÕES DE APOIO (pedacinhos reutilizáveis)
# -----------------------------------------------------------------------------

def e(texto):
    """Protege um texto antes de colocá-lo no HTML (aspas, < e > não quebram nada)."""
    return html.escape(texto, quote=True)


def caminho(id_estoria, cod):
    """Endereço de uma versão: /e/<id>/ no Brasil, /e/<id>/pt-pt/ em Portugal,
    /e/<id>/<cod>/ nas outras."""
    return f"/e/{id_estoria}/{PASTA[cod]}/" if PASTA[cod] else f"/e/{id_estoria}/"


def texto_no_idioma(estoria, campo, sufixo):
    """Pega um texto do catálogo no idioma certo.
    Ex.: campo='title', sufixo='_de' → procura 'title_de'.
    Se o idioma não existir naquela estória, usa o português (que nunca falta)."""
    return estoria.get(campo + sufixo) or estoria.get(campo, "")


def texto_da_parte(estoria, modelo):
    """ "Parte 1 de 3" — só em estória dividida de verdade (D-CONT-3):
    a ficha precisa ter "parte" e "totalPartes" fazendo sentido.
    Estória independente (o caso de hoje) devolve texto vazio."""
    p, t = estoria.get("parte"), estoria.get("totalPartes")
    if isinstance(p, int) and isinstance(t, int) and t >= 2 and 1 <= p <= t:
        return modelo.format(p=p, t=t)
    return ""


def montar_versao(estoria, idioma):
    """Monta o HTML de UMA versão (um idioma) de UMA estória."""
    cod, sufixo, _bandeira, arquivo_politica, html_lang, og_locale, _nome = idioma
    ui = TEXTOS_UI[cod]
    id_estoria = estoria["id"]

    titulo = texto_no_idioma(estoria, "title", sufixo)
    # A descrição LONGA (descriptionDetailed) vai no corpo; se faltar, a curta.
    descricao = (texto_no_idioma(estoria, "descriptionDetailed", sufixo)
                 or texto_no_idioma(estoria, "description", sufixo))
    # A CURTA vai para o Google e para a prévia do WhatsApp.
    desc_curta = texto_no_idioma(estoria, "description", sufixo)

    # As 8 versões se apontam umas às outras; a inglesa é a "padrão"
    # (x-default), como na página principal (D-SITE-9).
    hreflang = "\n".join(
        f'<link rel="alternate" hreflang="{i[4]}" href="{DOMINIO}{caminho(id_estoria, i[0])}">'
        for i in IDIOMAS)
    hreflang += f'\n<link rel="alternate" hreflang="x-default" href="{DOMINIO}{caminho(id_estoria, "en")}">'

    # Bandeiras: links de verdade, a da versão atual acesa. O data-idioma
    # faz o navegador lembrar a escolha (D-SITE-9).
    bandeiras = "\n".join(
        f'    <a href="{caminho(id_estoria, i[0])}" hreflang="{i[4]}" lang="{i[4]}" data-idioma="{i[0]}" aria-label="{i[6]}"'
        + (' class="ativa" aria-current="page"' if i[0] == cod else "")
        + f'>{i[2]}</a>'
        for i in IDIOMAS)

    # Selos: "Grátis" só nas gratuitas; "Parte X de Y" só em estória dividida.
    selos = ""
    if estoria.get("tier") == "free":
        selos += f'<span class="selo selo-gratis">{e(ui["gratis"])}</span>'
    parte = texto_da_parte(estoria, ui["parte_de"])
    if parte:
        selos += f'<span class="selo selo-parte">{e(parte)}</span>'

    # D-SITE-10: estória agendada ganha o selo "Em breve" e a frase com a
    # data por extenso. Os dois levam a hora da liberação (data-ate, UTC):
    # o script da página os apaga sozinho quando essa hora passa.
    # O estilo vai DENTRO dos dois (style="..."), e não no molde: assim as
    # páginas das outras estórias não mudam nada (nem a data no sitemap).
    chega_em = ""
    if id_estoria in EM_BREVE:
        ate = hora_da_liberacao_utc(id_estoria)
        tx = TEXTOS_EM_BREVE[cod]
        selos += (f'<span class="selo" style="background:#0D1B2A" data-ate="{ate}">'
                  f'{e(tx["selo"])}</span>')
        data_longa = data_no_idioma(id_estoria, cod, longa=True)
        chega_em = (f'\n    <p style="margin-top:8px;font-weight:800;font-size:.95rem;color:#1A7A5E" '
                    f'data-ate="{ate}">{e(tx["linha"].format(data=data_longa))}</p>')
    selos = f'    <div class="selos">{selos}</div>' if selos else ""

    # O script de "ir para o idioma" só existe na porta de entrada: a versão
    # sem idioma no endereço (/e/<id>/), que o app e o QR usam (D-SITE-9).
    ir = ""
    if not PASTA[cod]:
        versoes = {i[0]: caminho(id_estoria, i[0]) for i in IDIOMAS}
        ir = script_porta_de_entrada(versoes, cod) + "\n"

    # Botão da App Store (D-SITE-8): só depois do lançamento E se o app já
    # estiver na loja da Apple. Fica embaixo do da Play, do mesmo jeito.
    botao_apple = ""
    if APP_PUBLICADO and LINK_APP_STORE:
        botao_apple = (f'\n    <a class="botao-play" href="{e(LINK_APP_STORE)}">'
                       f'{e(TEXTOS_HOME[cod]["btn_app_store"])}</a>')

    trocas = {
        "__HTML_LANG__": html_lang,
        "__OG_LOCALE__": og_locale,
        "__TITULO__": e(titulo),
        "__MARCA__": e(ui["marca"]),
        "__DESC_CURTA__": e(desc_curta),
        "__URL__": DOMINIO + caminho(id_estoria, cod),
        "__HREFLANG__": hreflang,
        "__IR_PARA_O_IDIOMA__": ir,
        # O script do "em breve" só entra na página da estória agendada.
        "__LEMBRAR_IDIOMA__": SCRIPT_LEMBRAR_IDIOMA.strip()
                              + (("\n" + SCRIPT_EM_BREVE.strip()) if chega_em else ""),
        "__CHEGA_EM__": chega_em,
        "__URL_CAPA__": f"{DOMINIO}/e/{id_estoria}/cover.webp",
        "__APP__": e(ui["app"]),
        "__TAGLINE__": e(ui["tagline"]),
        "__ROTULO_IDIOMAS__": e(ui["idiomas"]),
        "__BANDEIRAS__": bandeiras,
        "__ID__": id_estoria,
        "__SELOS__": selos,
        "__DESCRICAO__": e(descricao),
        "__COMO__": e(ui["como"]),
        "__LINK_PLAY__": e(link_play_da_estoria(id_estoria, cod)),
        "__BOTAO__": e(ui["botao"]),
        "__BOTAO_APPLE__": botao_apple,
        "__HOME__": ui["home"],
        "__INICIO__": e(ui["inicio"]),
        "__POLITICA_ARQ__": arquivo_politica,
        "__POLITICA__": e(ui["politica"]),
    }
    pagina = MOLDE_HTML
    for lacuna, valor in trocas.items():
        pagina = pagina.replace(lacuna, valor)
    return pagina


def gerar_pagina(estoria):
    """Fabrica as 8 versões de UMA estória e copia a capa."""
    id_estoria = estoria["id"]
    pasta = PASTA_SAIDA / id_estoria          # ex.: e/dudu_03.../
    pasta.mkdir(parents=True, exist_ok=True)  # cria a pasta (se já existe, ok)

    # --- 1) Copia a imagem da capa do projeto Flutter para a pasta da estória ---
    capa_origem = PASTA_ESTORIAS / estoria["folder"] / estoria.get("coverImage", "cover.webp")
    tem_capa = capa_origem.exists()
    if tem_capa:
        shutil.copy2(capa_origem, pasta / "cover.webp")
    else:
        # Sem capa a página ainda funciona — só avisa para você resolver depois.
        print(f"  ⚠️  capa não encontrada: {capa_origem}")

    # --- 2) Grava uma página por idioma ---
    for idioma in IDIOMAS:
        sub = PASTA[idioma[0]]                  # "" no Brasil, "pt-pt" em Portugal, "en"...
        destino = pasta / sub / "index.html" if sub else pasta / "index.html"
        destino.parent.mkdir(exist_ok=True)
        destino.write_text(montar_versao(estoria, idioma), encoding="utf-8")

    aviso_capa = "" if tem_capa else "  (SEM CAPA)"
    print(f"  ✅ /e/{id_estoria}/ (+{len(IDIOMAS) - 1} idiomas){aviso_capa}")


# -----------------------------------------------------------------------------
# BLOCO 4 — O PROGRAMA PRINCIPAL (o que roda de fato)
# -----------------------------------------------------------------------------

def main():
    print("Gerador de páginas de estória — Na Mesma Estória\n")

    # Confere se o catálogo existe antes de qualquer coisa:
    if not CAMINHO_CATALOG.exists():
        print(f"❌ Não achei o catálogo em: {CAMINHO_CATALOG}")
        print("   Ajuste a variável PROJETO no topo do script.")
        return

    estorias = carregar_estorias()

    geradas, puladas = 0, 0
    for estoria in estorias:
        # Pula estórias de teste (qualquer id com "dummy" no nome):
        if "dummy" in estoria["id"]:
            print(f"  ⏭️  pulada (teste): {estoria['id']}")
            puladas += 1
            continue
        gerar_pagina(estoria)
        geradas += 1

    # Avisa de pasta em e/ que não é de nenhuma estória do catálogo
    # (ex.: id antigo). O script não apaga nada sozinho: você decide.
    ids = {s["id"] for s in estorias}
    sobras = [p.name for p in PASTA_SAIDA.iterdir() if p.is_dir() and p.name not in ids]
    if sobras:
        print("\n⚠️  Pastas em e/ fora do catálogo:", ", ".join(sorted(sobras)))

    print(f"\nPronto: {geradas} estória(s) × {len(IDIOMAS)} idiomas, {puladas} pulada(s).")
    print(f"Resultado em: {PASTA_SAIDA}")
    print("Próximo passo: rodar o gerar_home.py e conferir com 'git status'.")


# Esta linha significa: "se este arquivo for executado direto, rode o main()".
if __name__ == "__main__":
    main()
