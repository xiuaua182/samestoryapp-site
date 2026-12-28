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
#   PARA IMPRIMIR (D-SITE-11): ele também copia as folhas de colorir e o
#   caderno de atividades para imprimir/<id>/, junta todas as folhas num PDF
#   só, fabrica a galeria "Para imprimir" (8 idiomas) e a história inteira
#   das grátis (/ler/<id>/). Ver o BLOCO 3b.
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
# "Para imprimir" (D-SITE-11) e YouTube (D-SITE-12): a regra de quem mostra
# o quê, os textos nos 8 idiomas e os endereços moram no gerar_home.py.
from gerar_home import (TEXTOS_IMPRIMIR, itens_para_imprimir, imagem_de_colorir, caminho_ler,
                        ordem_na_vitrine, arquivo_do_app, CAMINHO_IMPRIMIR, canal_youtube,
                        link_play as link_play_da_pagina, ARQUIVO_TODAS, ENDERECO_TODAS,
                        resumo_todas, APP)
# "Para conversar depois da história" (D-SITE-14): os textos moram num
# arquivo só deles, para mudar uma frase sem mexer no código.
from gerar_home import ainda_em_breve
from textos_conversa import CONVERSA, ROTULOS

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
    ("pt_PT", "_pt_PT", "🇵🇹", "pt-pt/privacidade.html", "pt-PT", "pt_PT", "Português (Portugal)"),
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
        # O fim do título no Google: as palavras que os pais buscam (D-SITE-13).
        "aba": ": história infantil | SameSTORY",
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
        # O fim do título no Google: as palavras que os pais buscam (D-SITE-13).
        "aba": ": história infantil | SameSTORY",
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
        "aba": ": bedtime story | SameSTORY",   # D-SITE-13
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
        "aba": ": cuento infantil | SameSTORY",   # D-SITE-13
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
        "aba": ": storia per bambini | SameSTORY",   # D-SITE-13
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
        "aba": ": Geschichte zum Vorlesen | SameSTORY",   # D-SITE-13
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
        "aba": " : histoire du soir | SameSTORY",   # D-SITE-13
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
        "aba": ": voorleesverhaal | SameSTORY",   # D-SITE-13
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
<title>__TITULO____FIM_DA_ABA__</title>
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
__CSS____CSS_CONVERSA__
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
__IMPRIMIR____CONVERSA__
  </div>
</main>

<footer><a href="__HOME__">__INICIO__</a> · <a href="__YOUTUBE__" rel="noopener" target="_blank">YouTube</a> · <a href="/__POLITICA_ARQ__">__POLITICA__</a></footer>
__LEMBRAR_IDIOMA__
</body>
</html>
"""

# O estilo comum das páginas que este script fabrica: a da estória, a
# galeria "Para imprimir" e a história na íntegra (D-SITE-11). Fica num
# lugar só para as três terem a mesma cara.
CSS_COMUM = """/* ===== Aparência da página (cores da marca) ===== */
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

/* Faixa "Para imprimir" (D-SITE-11): botões compactos lado a lado, como na
   capa do app (D-IMP-12): ícone em cima, nome curto embaixo. Verde = grátis. */
.imprimir{margin-top:22px;padding-top:18px;border-top:1px solid #EFE6DC}
.imprimir-titulo{font-weight:800;font-size:.95rem}
.imprimir-botoes{display:flex;gap:10px;margin-top:10px}
.imprimir-botoes a{flex:1;min-height:64px;display:flex;flex-direction:column;align-items:center;
  justify-content:center;gap:3px;text-decoration:none;color:var(--verde-pai);font-weight:800;
  font-size:.85rem;border:2px solid var(--verde-pai);border-radius:14px;padding:8px 6px;text-align:center}
.imprimir-botoes .ico{font-size:1.35rem;line-height:1}
.imprimir-mais{display:inline-block;margin-top:12px;font-size:.88rem;font-weight:800;color:var(--verde-pai)}
@media (prefers-reduced-motion: reduce){ *{transition:none!important} }"""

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


def botoes_de_imprimir(id_estoria, cod, itens, recuo="    "):
    """Os botões compactos do "Para imprimir" (D-SITE-11), só os que a
    estória tem: Colorir · Atividades · História. Os PDFs abrem numa aba
    nova; a história abre a página dela, no mesmo idioma. O nome completo
    ("Caderno de atividades") aparece ao segurar o dedo ou o mouse."""
    TI = TEXTOS_IMPRIMIR[cod]
    opcoes = [
        ("colorir", "🖍️", f"/imprimir/{id_estoria}/colorir.pdf", TI["c_colorir"], TI["colorir"], True),
        ("atividades", "✏️", f"/imprimir/{id_estoria}/atividades.pdf", TI["c_atividades"], TI["atividades"], True),
        ("historia", "📖", caminho_ler(id_estoria, cod), TI["c_historia"], TI["historia"], False),
    ]
    links = []
    for chave, icone, endereco, curto, longo, aba_nova in opcoes:
        if chave not in itens:
            continue
        alvo = ' target="_blank" rel="noopener"' if aba_nova else ""
        links.append(f'{recuo}  <a href="{endereco}"{alvo} title="{e(longo)}">'
                     f'<span class="ico" aria-hidden="true">{icone}</span>{e(curto)}</a>')
    return f'{recuo}<div class="imprimir-botoes">\n' + "\n".join(links) + f'\n{recuo}</div>'


def faixa_imprimir(id_estoria, cod, itens):
    """A faixa "Para imprimir" da página da estória, embaixo do botão da
    Play. Estória sem nada para imprimir (ex.: "em breve") não tem faixa."""
    if not itens:
        return ""
    TI = TEXTOS_IMPRIMIR[cod]
    return (f'    <div class="imprimir">\n'
            f'      <p class="imprimir-titulo">🖍️ {e(TI["titulo"])}</p>\n'
            f'{botoes_de_imprimir(id_estoria, cod, itens, "      ")}\n'
            f'      <a class="imprimir-mais" href="{CAMINHO_IMPRIMIR[cod]}">{e(TI["grade_h2"])} →</a>\n'
            f'    </div>')


# O estilo do bloco de conversa. Só entra na página que tem o bloco: assim as
# outras páginas não mudam nada (nem a data delas no sitemap).
CSS_CONVERSA = """
/* "Para conversar depois da história" (D-SITE-14) */
.conversa{margin-top:22px;padding-top:2px;border-top:1px solid #EFE6DC;line-height:1.55}
.conversa h2{font-size:1.12rem;font-weight:800;line-height:1.3;margin:20px 0 8px}
.conversa ul{padding-left:20px}
.conversa li+li{margin-top:8px}
.conversa a{color:var(--verde-pai);font-weight:800}
.conversa .plano{margin-top:20px;font-size:.9rem}"""


def outras_do_personagem(estoria, quantas=3):
    """Até 3 outras histórias do mesmo personagem que já estão no app.
    Começa pela seguinte na ordem e dá a volta: cada página aponta para
    histórias diferentes. As "em breve" ficam de fora."""
    todas = sorted((s for s in carregar_estorias() if s["characterId"] == estoria["characterId"]),
                   key=lambda s: s.get("episodeNumber") or 0)
    lugar = [s["id"] for s in todas].index(estoria["id"])
    seguintes = todas[lugar + 1:] + todas[:lugar]
    return [s for s in seguintes if not ainda_em_breve(s["id"])][:quantas]


def bloco_conversa(estoria, idioma):
    """O bloco "Para conversar depois da história" (D-SITE-14), nos 8 idiomas:
    3 perguntas, um recado para o adulto, links para outras do personagem e o
    aviso do plano. Sem texto pronto naquele idioma, devolve vazio."""
    cod, sufixo = idioma[0], idioma[1]
    textos, R = CONVERSA[cod].get(estoria["id"]), ROTULOS[cod]
    if not textos:
        return ""

    def t(texto):
        """Protege o texto. No francês, cola os sinais ? ! « » na palavra
        vizinha, para nenhum cair sozinho na linha de baixo."""
        if cod == "fr":
            for sinal in ("?", "!", ":", "»"):
                texto = texto.replace(" " + sinal, "\u00a0" + sinal)
            texto = texto.replace("« ", "«\u00a0")
        return e(texto)

    perguntas = "\n".join(f"        <li>{t(p)}</li>" for p in textos["conversa"])
    bloco = (f'\n    <section class="conversa">\n'
             f'      <h2>{t(R["titulo"])}</h2>\n'
             f'      <ul>\n{perguntas}\n      </ul>\n'
             f'      <h2>{t(textos["pergunta"])}</h2>\n'
             f'      <p>{t(textos["recado"])}</p>\n')
    # Links para outras histórias do mesmo personagem, no mesmo idioma.
    # Personagem novo, ainda sem subtítulo no ROTULOS, fica sem os links.
    mais, outras = R["mais"].get(estoria["characterId"]), outras_do_personagem(estoria)
    if mais and outras:
        links = "\n".join(f'        <li><a href="{caminho(s["id"], cod)}">{e(texto_no_idioma(s, "title", sufixo))}</a></li>'
                          for s in outras)
        bloco += f'      <h2>{t(mais)}</h2>\n      <ul>\n{links}\n      </ul>\n'
    # Quem é grátis diz que é grátis; quem é do plano avisa, sem preço.
    aviso = R["gratis"] if estoria.get("tier") == "free" else R["plano"]
    return bloco + f'      <p class="plano">{t(aviso)}</p>\n    </section>'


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

    conversa = bloco_conversa(estoria, idioma)

    trocas = {
        "__CSS_CONVERSA__": CSS_CONVERSA if conversa else "",
        "__CONVERSA__": conversa,
        "__CSS__": CSS_COMUM,          # primeiro: o estilo entra antes das outras trocas
        "__IMPRIMIR__": faixa_imprimir(id_estoria, cod, itens_para_imprimir(estoria)),
        "__YOUTUBE__": canal_youtube(cod),
        "__HTML_LANG__": html_lang,
        "__OG_LOCALE__": og_locale,
        "__TITULO__": e(titulo),
        "__MARCA__": e(ui["marca"]),
        # Idioma sem "aba" própria segue como antes: " · " e a marca (D-SITE-13).
        "__FIM_DA_ABA__": e(ui.get("aba", " · " + ui["marca"])),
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
# BLOCO 3b — PARA IMPRIMIR (D-SITE-11)
#
# Em palavras simples, este bloco:
#   1) copia do app, para imprimir/<id>/, a folha de colorir (PDF), a
#      miniatura do desenho e o caderno de atividades (de todas, D-COLOR-17);
#   2) junta todas as folhas de colorir num PDF só (o "imprimir todas");
#   3) fabrica a galeria "Para imprimir" nos 8 idiomas;
#   4) fabrica a história na íntegra das grátis, nos 8 idiomas (/ler/<id>/);
#   5) apaga de imprimir/ e ler/ o que não vale mais (ex.: uma estória que
#      deixou de ser grátis perde o texto inteiro no site).
# Nada disso mora em /e/: o app do Android abre sozinho tudo o que começa
# com /e/ (App Links), e o PDF nunca chegaria a abrir.
# -----------------------------------------------------------------------------

SITE = Path(__file__).parent
PASTA_IMPRIMIR = SITE / "imprimir"
PASTA_LER = SITE / "ler"

# Arquivo no app → nome no site, e qual item ele serve.
ARQUIVOS_DE_IMPRIMIR = [
    ("colorir", "coloring.pdf", "colorir.pdf"),
    ("colorir", "colorir_mini.webp", "colorir.webp"),
    ("atividades", "atividades.pdf", "atividades.pdf"),
]


def copiar_para_imprimir(estoria, itens):
    """Copia os arquivos de imprimir desta estória e devolve os nomes que
    ficaram na pasta dela (para a faxina saber o que é sobra)."""
    pasta = PASTA_IMPRIMIR / estoria["id"]
    nomes = set()
    for item, no_app, no_site in ARQUIVOS_DE_IMPRIMIR:
        origem = arquivo_do_app(estoria, no_app)
        if item in itens and origem.exists():
            pasta.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(origem, pasta / no_site)
            nomes.add(no_site)
    return nomes


# Roda no Python da "caixinha" do app (scripts/.venv), que tem o pypdf.
# Junta as folhas na ordem dada. O resultado é sempre o mesmo, byte por
# byte, para as mesmas folhas: rodar de novo sem mudança não muda o arquivo.
_JUNTAR_PDFS = """
import sys
from pypdf import PdfWriter
destino, origens = sys.argv[1], sys.argv[2:]
saida = PdfWriter()
for arquivo in origens:
    saida.append(arquivo)
saida.compress_identical_objects()
saida.write(destino)
"""


def juntar_todas_as_folhas(estorias):
    """O PDF com TODAS as folhas de colorir (D-SITE-11, item 7), na ordem
    da galeria. Sem a biblioteca pypdf, o PDF antigo sai (ficaria velho)
    e o botão "imprimir todas" some do site; o resto continua igual."""
    import subprocess, tempfile
    folhas = [str(arquivo_do_app(s, "coloring.pdf")) for s in estorias]
    python = APP / "scripts" / ".venv" / "bin" / "python"
    with tempfile.TemporaryDirectory() as tmp:
        provisorio = Path(tmp) / "todas.pdf"
        deu_certo = python.exists() and folhas and subprocess.run(
            [str(python), "-c", _JUNTAR_PDFS, str(provisorio)] + folhas,
            capture_output=True).returncode == 0
        if not deu_certo:
            if ARQUIVO_TODAS.exists():
                ARQUIVO_TODAS.unlink()
            print("  ⚠️  não consegui juntar as folhas (falta o pypdf na caixinha?): sem o botão 'imprimir todas'.")
            print("      Para instalar: scripts/.venv/bin/python -m pip install pypdf==7.4.2  (na pasta do app)")
            return
        novo = provisorio.read_bytes()
    PASTA_IMPRIMIR.mkdir(exist_ok=True)
    if not ARQUIVO_TODAS.exists() or ARQUIVO_TODAS.read_bytes() != novo:
        ARQUIVO_TODAS.write_bytes(novo)
    print(f"  ✅ {ENDERECO_TODAS}: {len(folhas)} folhas, {len(novo) // 1024} KB")


def hreflang_de(caminho_de):
    """As 8 versões de uma página se apontando umas às outras; o inglês é o
    padrão (x-default), como no resto do site. caminho_de(cod) → endereço."""
    linhas = [f'<link rel="alternate" hreflang="{i[4]}" href="{DOMINIO}{caminho_de(i[0])}">' for i in IDIOMAS]
    linhas.append(f'<link rel="alternate" hreflang="x-default" href="{DOMINIO}{caminho_de("en")}">')
    return "\n".join(linhas)


def bandeiras_de(caminho_de, cod):
    """As bandeiras do topo, levando à mesma página nos outros idiomas."""
    return "\n".join(
        f'    <a href="{caminho_de(i[0])}" hreflang="{i[4]}" lang="{i[4]}" data-idioma="{i[0]}" aria-label="{i[6]}"'
        + (' class="ativa" aria-current="page"' if i[0] == cod else "")
        + f'>{i[2]}</a>'
        for i in IDIOMAS)


# O estilo que só a galeria e a história na íntegra usam (além do comum).
CSS_IMPRIMIR = """
.ceu a.app{color:#fff;text-decoration:none}
.ceu h1{font-size:clamp(1.6rem,5vw,2.2rem);font-weight:800;line-height:1.2;margin-top:12px}
.ceu .intro{max-width:56ch;margin:10px auto 0;opacity:.9;font-size:.98rem;line-height:1.55}
.largo{width:min(94%,980px);margin:-40px auto 32px}
.bloco{background:#fff;border-radius:22px;box-shadow:0 8px 30px rgba(27,45,79,.10);padding:24px 22px 26px;margin-bottom:22px}
.bloco h2{font-size:clamp(1.15rem,3vw,1.35rem);font-weight:800;line-height:1.25}
.bloco .sub{margin-top:6px;font-size:.95rem;line-height:1.5;opacity:.8}
/* As 3 grátis: uma coluna no celular, três a partir de 600 px. */
.gratis-grade{display:grid;grid-template-columns:1fr;gap:18px;margin-top:18px}
@media (min-width:600px){.gratis-grade{grid-template-columns:repeat(3,1fr)}}
/* No celular, cada grátis é uma linha: capa pequena à esquerda, título e
   botões à direita (senão as 3 capas enchem a tela e escondem os desenhos).
   A partir de 600 px, viram três cartões lado a lado, com a capa em cima. */
.gratis-card{border:1px solid #EFE6DC;border-radius:18px;overflow:hidden;display:grid;
  grid-template-columns:clamp(72px,22vw,96px) 1fr;gap:12px;align-items:center;padding:12px}
.gratis-card img{width:100%;height:auto;aspect-ratio:1/1;object-fit:cover;display:block;border-radius:12px}
.gratis-card .corpo{min-width:0}
.gratis-card .imprimir-botoes{gap:6px}
.gratis-card .imprimir-botoes a{font-size:.78rem;min-height:56px;padding:6px 4px}
@media (min-width:600px){
  .gratis-card{display:flex;flex-direction:column;align-items:stretch;padding:0;gap:0}
  .gratis-card img{border-radius:0}
  .gratis-card .corpo{padding:12px 14px 16px}
}
.gratis-card h3{font-size:1rem;font-weight:800;line-height:1.3}
/* Os desenhos: 2 / 3 / 4 colunas (<600 / <800 / ≥800 px), folha branca 3:4. */
.desenhos{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:18px}
@media (min-width:600px){.desenhos{grid-template-columns:repeat(3,1fr)}}
@media (min-width:800px){.desenhos{grid-template-columns:repeat(4,1fr)}}
.desenho{display:flex;flex-direction:column}   /* o botão do caderno fica sempre no pé do cartão */
.desenho a{text-decoration:none;color:var(--azul-noite)}
.desenho > a:first-child{flex:1;margin-bottom:6px}
/* O botãozinho do caderno embaixo de cada desenho (D-COLOR-17): 48 px de altura para o dedo. */
.desenho a.desenho-ativ{display:flex;align-items:center;justify-content:center;min-height:48px;
  border:2px solid var(--verde-pai);border-radius:12px;color:var(--verde-pai);font-weight:800;font-size:.85rem}
.desenho .folha{display:block;aspect-ratio:3/4;background:#fff;border:1px solid #E8DDD2;border-radius:12px;
  overflow:hidden;box-shadow:0 4px 12px rgba(13,27,42,.08)}
.desenho img{width:100%;height:100%;object-fit:contain;display:block}
.desenho strong{display:block;font-size:.88rem;font-weight:800;line-height:1.25;margin-top:6px}
.todas{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;margin-top:16px}
.botao-contorno{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:10px 20px;
  border:2px solid var(--verde-pai);border-radius:999px;color:var(--verde-pai);font-weight:800;
  text-decoration:none;font-size:.98rem;background:#fff;font-family:inherit;cursor:pointer}
.todas small{font-size:.85rem;opacity:.7}
/* A história na íntegra */
.leitura{width:min(92%,680px);background:#fff;border-radius:22px;box-shadow:0 8px 30px rgba(27,45,79,.14);
  margin:-40px auto 32px;padding:24px 24px 30px}
.leitura .topo{display:flex;gap:16px;align-items:center}
.leitura .topo img{width:clamp(76px,22vw,110px);height:auto;aspect-ratio:1/1;border-radius:16px;object-fit:cover;flex-shrink:0}
.leitura .nota{font-size:.88rem;line-height:1.45;opacity:.75;margin-top:6px}
.acoes-ler{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.botao-cheio{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:10px 22px;
  border:0;border-radius:999px;background:var(--verde-pai);color:#fff;font-weight:800;font-size:.98rem;
  font-family:inherit;cursor:pointer;text-decoration:none}
.pagina{margin-top:22px;padding-top:16px;border-top:1px dashed #E8DDD2}
.pagina .num{font-size:.75rem;font-weight:800;opacity:.45;letter-spacing:.08em}
.pagina p{font-size:1.08rem;line-height:1.7;margin-top:6px}
.pagina p.fala{color:var(--verde-pai)}   /* falas em Verde Pai, como no papel do app (D-IMP-7) */
.fim-app{margin-top:28px;padding-top:20px;border-top:1px solid #EFE6DC}
/* Na impressão: só a capa, o título e o texto. Somem o topo azul, os
   botões e o convite do app; o fundo fica branco para gastar pouca tinta. */
@media print{
  .ceu,.acoes-ler,.nao-imprimir,footer{display:none!important}
  body{background:#fff}
  .leitura{box-shadow:none;margin:0;width:100%;padding:0}
  .pagina p{break-inside:avoid}
}"""


MOLDE_GALERIA = """<!DOCTYPE html>
<!-- Gerado pelo gerar_paginas_estorias.py (D-SITE-11). Não edite à mão. -->
<html lang="__HTML_LANG__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITULO__</title>
<meta name="description" content="__DESC__">
<link rel="canonical" href="__URL__">
__HREFLANG__
<meta property="og:type" content="website">
<meta property="og:site_name" content="SameSTORY">
<meta property="og:locale" content="__OG_LOCALE__">
<meta property="og:url" content="__URL__">
<meta property="og:title" content="__TITULO__">
<meta property="og:description" content="__DESC__">
<meta property="og:image" content="__DOMINIO__/og-capa.jpg">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;700;800&display=swap" rel="stylesheet">
<style>
__CSS__
</style>
</head>
<body>

<!-- Topo azul: o app, o título da galeria, a explicação e as bandeiras -->
<header class="ceu">
  <a class="app" href="__HOME__">SameSTORY</a>
  <h1>🖍️ __H1__</h1>
  <p class="intro">__INTRO__</p>
  <nav class="bandeiras" aria-label="__ROTULO_IDIOMAS__">
__BANDEIRAS__
  </nav>
</header>

<main class="largo">
  <!-- 1) As 3 grátis, completas: colorir, atividades e a história -->
  <section class="bloco">
    <h2>__GRATIS_H2__</h2>
    <p class="sub">__GRATIS_P__</p>
    <div class="gratis-grade">
__GRATIS__
    </div>
  </section>

  <!-- 2) O desenho de colorir de todas as publicadas; o toque abre o PDF -->
  <section class="bloco">
    <h2>__GRADE_H2__</h2>
    <p class="sub">__GRADE_P__</p>
__TODAS__
    <div class="desenhos">
__DESENHOS__
    </div>
  </section>

  <!-- 3) O convite para o app -->
  <section class="bloco">
    <h2>__APP_H2__</h2>
    <p class="sub">__APP_P__</p>
    <a class="botao-play" href="__LINK_PLAY__">__BOTAO__</a>__BOTAO_APPLE__
  </section>
</main>

<footer><a href="__HOME__">__INICIO__</a> · <a href="__YOUTUBE__" rel="noopener" target="_blank">YouTube</a> · <a href="/__POLITICA_ARQ__">__POLITICA__</a></footer>
__LEMBRAR_IDIOMA__
</body>
</html>
"""


MOLDE_LER = """<!DOCTYPE html>
<!-- Gerado pelo gerar_paginas_estorias.py (D-SITE-11). Não edite à mão. -->
<html lang="__HTML_LANG__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITULO_ABA__ · __MARCA__</title>
<meta name="description" content="__DESC__">
<link rel="canonical" href="__URL__">
__HREFLANG__
<meta property="og:type" content="article">
<meta property="og:site_name" content="SameSTORY">
<meta property="og:locale" content="__OG_LOCALE__">
<meta property="og:url" content="__URL__">
<meta property="og:title" content="__TITULO_ABA__">
<meta property="og:description" content="__DESC__">
<meta property="og:image" content="__DOMINIO__/e/__ID__/cover.webp">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;700;800&display=swap" rel="stylesheet">
<style>
__CSS__
</style>
</head>
<body>

<header class="ceu">
  <a class="app" href="__HOME__">SameSTORY</a>
  <div class="tagline">__TAGLINE__</div>
  <nav class="bandeiras" aria-label="__ROTULO_IDIOMAS__">
__BANDEIRAS__
  </nav>
</header>

<!-- A história: capa pequena, título e o texto completo, página a página.
     O "Imprimir" usa a impressão do próprio navegador (que também salva em PDF). -->
<main class="leitura">
  <div class="topo">
    <img src="/e/__ID__/cover.webp" alt="" width="1024" height="1024">
    <div>
      <h1 lang="__LANG_TEXTO__">__TITULO__</h1>
      <p class="nota">__NOTA__</p>
    </div>
  </div>
  <div class="acoes-ler">
    <button class="botao-cheio" type="button" onclick="window.print()">🖨️ __IMPRIMIR__</button>
__OUTROS_BOTOES__
  </div>
  <article lang="__LANG_TEXTO__">
__PAGINAS__
  </article>
  <div class="fim-app nao-imprimir">
    <p class="como">__COMO__</p>
    <a class="botao-play" href="__LINK_PLAY__">__BOTAO__</a>__BOTAO_APPLE__
  </div>
</main>

<footer><a href="__SOBRE_LINK__">__SOBRE__</a> · <a href="__HOME__">__INICIO__</a> · <a href="__YOUTUBE__" rel="noopener" target="_blank">YouTube</a> · <a href="/__POLITICA_ARQ__">__POLITICA__</a></footer>
__LEMBRAR_IDIOMA__
</body>
</html>
"""


def preencher(molde, trocas):
    """Troca cada __LACUNA__ do molde pelo valor dela (o estilo primeiro)."""
    for lacuna, valor in trocas.items():
        molde = molde.replace(lacuna, valor)
    return molde


def botao_apple(cod, recuo="\n    "):
    """O botão da App Store, quando o app estiver lá (D-SITE-8)."""
    if APP_PUBLICADO and LINK_APP_STORE:
        return f'{recuo}<a class="botao-play" href="{e(LINK_APP_STORE)}">{e(TEXTOS_HOME[cod]["btn_app_store"])}</a>'
    return ""


def gerar_galerias(estorias):
    """A galeria "Para imprimir" nos 8 idiomas (D-SITE-11)."""
    com_colorir = sorted((s for s in estorias if "colorir" in itens_para_imprimir(s)), key=ordem_na_vitrine)
    gratis = [s for s in com_colorir if s.get("tier") == "free"]
    for idioma in IDIOMAS:
        cod, sufixo, _b, arquivo_politica, html_lang, og_locale, _n = idioma
        TI, ui = TEXTOS_IMPRIMIR[cod], TEXTOS_UI[cod]
        # As 3 grátis: capa, título (que leva à página da estória) e os botões.
        cartoes_gratis = "\n".join(
            f'      <div class="gratis-card">\n'
            f'        <img src="/img/capas/{s["id"]}.webp" alt="" width="360" height="360" loading="lazy" decoding="async">\n'
            f'        <div class="corpo">\n'
            f'          <h3>{e(texto_no_idioma(s, "title", sufixo))}</h3>\n'
            f'{botoes_de_imprimir(s["id"], cod, itens_para_imprimir(s), "          ")}\n'
            f'        </div>\n'
            f'      </div>' for s in gratis)
        # Os desenhos de todas as publicadas: o toque no desenho abre a folha
        # de colorir; embaixo, o botão do caderno de atividades, que também é
        # de todas (D-COLOR-17). Link não pode ficar dentro de link, por isso
        # o cartão é uma caixa com os dois lado a lado.
        def cartao_desenho(s):
            titulo = e(texto_no_idioma(s, "title", sufixo))
            atividades = ""
            if "atividades" in itens_para_imprimir(s):
                atividades = (f'<a class="desenho-ativ" href="/imprimir/{s["id"]}/atividades.pdf" target="_blank" rel="noopener"'
                              f' title="{e(TI["atividades"])}">✏️ {e(TI["c_atividades"])}</a>')
            return (f'      <div class="desenho"><a href="/imprimir/{s["id"]}/colorir.pdf" target="_blank" rel="noopener" title="{e(TI["colorir"])}">'
                    f'<span class="folha"><img src="{imagem_de_colorir(s)}" alt="" width="360" height="480" loading="lazy" decoding="async"></span>'
                    f'<strong>{titulo}</strong></a>{atividades}</div>')
        desenhos = "\n".join(cartao_desenho(s) for s in com_colorir)
        resumo = resumo_todas(cod, len(com_colorir))
        todas = "" if not resumo else (
            f'    <div class="todas"><a class="botao-contorno" href="{ENDERECO_TODAS}" target="_blank" rel="noopener">'
            f'🖨️ {e(TI["todas"])}</a><small>{e(resumo)}</small></div>')
        caminho_de = lambda c: CAMINHO_IMPRIMIR[c]
        pagina = preencher(MOLDE_GALERIA, {
            "__CSS__": CSS_COMUM + "\n" + CSS_IMPRIMIR,
            "__HTML_LANG__": html_lang, "__OG_LOCALE__": og_locale,
            "__TITULO__": e(TI["gal_title"]), "__DESC__": e(TI["gal_desc"]),
            "__URL__": DOMINIO + CAMINHO_IMPRIMIR[cod], "__DOMINIO__": DOMINIO,
            "__HREFLANG__": hreflang_de(caminho_de),
            "__HOME__": ui["home"], "__H1__": e(TI["titulo"]), "__INTRO__": e(TI["gal_intro"]),
            "__ROTULO_IDIOMAS__": e(ui["idiomas"]), "__BANDEIRAS__": bandeiras_de(caminho_de, cod),
            "__GRATIS_H2__": e(TI["gratis_h2"]), "__GRATIS_P__": e(TI["gratis_p"]), "__GRATIS__": cartoes_gratis,
            "__GRADE_H2__": e(TI["grade_h2"]), "__GRADE_P__": e(TI["grade_p"]),
            "__TODAS__": todas, "__DESENHOS__": desenhos,
            "__APP_H2__": e(TI["app_h2"]), "__APP_P__": e(TI["app_p"]),
            "__LINK_PLAY__": e(link_play_da_pagina(cod)), "__BOTAO__": e(ui["botao"]),
            "__BOTAO_APPLE__": botao_apple(cod),
            "__INICIO__": e(ui["inicio"]), "__YOUTUBE__": canal_youtube(cod),
            "__POLITICA_ARQ__": arquivo_politica, "__POLITICA__": e(ui["politica"]),
            "__LEMBRAR_IDIOMA__": SCRIPT_LEMBRAR_IDIOMA.strip(),
        })
        destino = SITE / CAMINHO_IMPRIMIR[cod].strip("/") / "index.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina, encoding="utf-8")
    print(f"  ✅ galeria \"Para imprimir\" × {len(IDIOMAS)} idiomas: {len(com_colorir)} folhas, {len(gratis)} grátis")


# Os marcadores de fala do leitor do app (D-IMP-7): linha que começa com
# um deles sai em Verde Pai. O texto nunca é mudado: sai como está no arquivo.
MARCADORES_DE_FALA = ("—", '"', "“", "«", "„")


def texto_da_historia(estoria, cod):
    """As páginas da história no idioma pedido, com o plano B do app
    (o idioma → inglês → português, IdiomasLeitura.cadeiaDeFallback).
    Devolve (o código do idioma que veio, a lista de páginas)."""
    import json
    for c in (cod, "en", "pt"):
        arquivo = arquivo_do_app(estoria, f"story_{c}.json")
        if arquivo.exists():
            return c, json.loads(arquivo.read_text(encoding="utf-8"))["pages"]
    return None, []


def gerar_historia_inteira(estoria):
    """A história na íntegra (D-SITE-11), uma página por idioma, em
    /ler/<id>/ (português) e /ler/<id>/<idioma>/. Só das grátis."""
    id_estoria = estoria["id"]
    itens = itens_para_imprimir(estoria)
    caminho_de = lambda c: caminho_ler(id_estoria, c)
    lang_do_codigo = {i[0]: i[4] for i in IDIOMAS}
    for idioma in IDIOMAS:
        cod, sufixo, _b, arquivo_politica, html_lang, og_locale, _n = idioma
        TI, ui = TEXTOS_IMPRIMIR[cod], TEXTOS_UI[cod]
        veio, paginas = texto_da_historia(estoria, cod)
        if not paginas:
            print(f"  ⚠️  sem texto da história: {id_estoria} ({cod})")
            continue
        titulo = texto_no_idioma(estoria, "title", sufixo)
        # Cada linha do texto vira um parágrafo; as falas ganham a cor verde.
        blocos = []
        for numero, pagina in enumerate(sorted(paginas, key=lambda p: p.get("pageNumber", 0)), start=1):
            linhas = [l.strip() for l in pagina.get("text", "").split("\n") if l.strip()]
            paragrafos = "\n".join(
                f'      <p class="fala">{e(l)}</p>' if l.startswith(MARCADORES_DE_FALA) else f'      <p>{e(l)}</p>'
                for l in linhas)
            blocos.append(f'    <section class="pagina">\n      <div class="num" aria-hidden="true">{numero}</div>\n{paragrafos}\n    </section>')
        # Colorir e atividades também à mão, ao lado do "Imprimir".
        outros = "\n".join(
            f'    <a class="botao-contorno" href="/imprimir/{id_estoria}/{arq}" target="_blank" rel="noopener">{icone} {e(TI[chave])}</a>'
            for chave, icone, arq in (("c_colorir", "🖍️", "colorir.pdf"), ("c_atividades", "✏️", "atividades.pdf"))
            if chave[2:] in itens)
        pagina = preencher(MOLDE_LER, {
            "__CSS__": CSS_COMUM + "\n" + CSS_IMPRIMIR,
            "__HTML_LANG__": html_lang, "__OG_LOCALE__": og_locale, "__LANG_TEXTO__": lang_do_codigo[veio],
            "__TITULO_ABA__": e(TI["ler_title"].format(titulo=titulo)), "__MARCA__": e(ui["marca"]),
            "__DESC__": e(TI["ler_desc"].format(titulo=titulo)),
            "__URL__": DOMINIO + caminho_de(cod), "__DOMINIO__": DOMINIO, "__ID__": id_estoria,
            "__HREFLANG__": hreflang_de(caminho_de),
            "__HOME__": ui["home"], "__TAGLINE__": e(ui["tagline"]),
            "__ROTULO_IDIOMAS__": e(ui["idiomas"]), "__BANDEIRAS__": bandeiras_de(caminho_de, cod),
            "__TITULO__": e(titulo), "__NOTA__": e(TI["ler_nota"]), "__IMPRIMIR__": e(TI["imprimir"]),
            "__OUTROS_BOTOES__": outros, "__PAGINAS__": "\n".join(blocos),
            "__COMO__": e(ui["como"]), "__LINK_PLAY__": e(link_play_da_estoria(id_estoria, cod)),
            "__BOTAO__": e(ui["botao"]), "__BOTAO_APPLE__": botao_apple(cod),
            "__SOBRE_LINK__": caminho(id_estoria, cod), "__SOBRE__": e(TI["sobre"]),
            "__INICIO__": e(ui["inicio"]), "__YOUTUBE__": canal_youtube(cod),
            "__POLITICA_ARQ__": arquivo_politica, "__POLITICA__": e(ui["politica"]),
            "__LEMBRAR_IDIOMA__": SCRIPT_LEMBRAR_IDIOMA.strip(),
        })
        destino = SITE / caminho_de(cod).strip("/") / "index.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina, encoding="utf-8")
    print(f"  📖 /ler/{id_estoria}/ (+{len(IDIOMAS) - 1} idiomas)")


def faxina(arquivos_validos, historias_validas):
    """Apaga de imprimir/ e ler/ o que não vale mais. Essas duas pastas são
    só deste script, então apagar a sobra é seguro (e o git guarda tudo).
    Sem isso, uma estória que deixou de ser grátis continuaria com o texto
    inteiro no site."""
    apagados = []
    if PASTA_IMPRIMIR.exists():
        for pasta in PASTA_IMPRIMIR.iterdir():
            if not pasta.is_dir():
                continue                      # o PDF de "todas" mora solto aqui
            if pasta.name not in arquivos_validos:
                shutil.rmtree(pasta)
                apagados.append(f"imprimir/{pasta.name}/")
                continue
            for arquivo in pasta.iterdir():
                if arquivo.name not in arquivos_validos[pasta.name]:
                    arquivo.unlink()
                    apagados.append(f"imprimir/{pasta.name}/{arquivo.name}")
    if PASTA_LER.exists():
        for pasta in PASTA_LER.iterdir():
            if pasta.is_dir() and pasta.name not in historias_validas:
                shutil.rmtree(pasta)
                apagados.append(f"ler/{pasta.name}/")
    if apagados:
        print("  🧹 saiu do site (não vale mais):", ", ".join(apagados))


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
    arquivos_validos, historias_validas = {}, set()   # para a faxina (D-SITE-11)
    for estoria in estorias:
        # Pula estórias de teste (qualquer id com "dummy" no nome):
        if "dummy" in estoria["id"]:
            print(f"  ⏭️  pulada (teste): {estoria['id']}")
            puladas += 1
            continue
        gerar_pagina(estoria)
        geradas += 1
        # Para imprimir (D-SITE-11): os arquivos e, nas grátis, a história inteira.
        itens = itens_para_imprimir(estoria)
        nomes = copiar_para_imprimir(estoria, itens)
        if nomes:
            arquivos_validos[estoria["id"]] = nomes
        if "historia" in itens:
            gerar_historia_inteira(estoria)
            historias_validas.add(estoria["id"])

    # O PDF com todas as folhas (antes da galeria: ela mostra o tamanho dele),
    # a galeria nos 8 idiomas e a faxina do que não vale mais.
    print()
    publicadas = sorted((s for s in estorias if "colorir" in itens_para_imprimir(s)), key=ordem_na_vitrine)
    juntar_todas_as_folhas(publicadas)
    gerar_galerias(estorias)
    faxina(arquivos_validos, historias_validas)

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
