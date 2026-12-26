# -*- coding: utf-8 -*-
# =============================================================================
# gerar_home.py — SameSTORY · a página principal nos 7 idiomas (D-SITE-1/2)
#
# O QUE ESTE SCRIPT FAZ (em palavras simples):
#   Monta a página principal do site em 8 idiomas a partir de UM molde só.
#   O texto de cada idioma mora no dicionário TEXTOS, mais abaixo; o desenho
#   da página (HTML e CSS) mora no MOLDE. Mudou um texto? Mude no TEXTOS.
#   Mudou o desenho? Mude no MOLDE e as 8 páginas mudam juntas.
#
#   Onde cada página vai parar:
#       português (Brasil)   → index.html        (samestoryapp.com/)
#       português (Portugal) → pt-pt/index.html  (samestoryapp.com/pt-pt/) — D-SITE-9
#       inglês               → en/index.html     (samestoryapp.com/en/)
#       espanhol             → es/index.html     ... e assim por diante: it, de, fr, nl
#
#   Quem chega de fora em samestoryapp.com/ é levado para o idioma do
#   navegador; fora dos 8, para o inglês (D-SITE-9, ver IDIOMA PELO NAVEGADOR).
#
#   As estórias (títulos e capas) vêm do catalog.json do app, no idioma de
#   cada página. As miniaturas das capas ficam em img/capas/<id>.webp.
#
# COMO RODAR (no Terminal do Mac, dentro da pasta do site):
#   python3 gerar_home.py
#   Rode de novo sempre que: mudar um texto aqui, publicar estória nova
#   (depois do gerar_paginas_estorias.py), mudar o desenho, trocar um vídeo
#   (tabela VIDEOS) ou rodar o gerar_sobre_nos.py.
#
#   Ele também: (1) refaz o sitemap.xml; (2) carimba canônica e hreflang no
#   <head> das páginas fixas (políticas, termos, exclusão de conta, crianças
#   e "Sobre nós") — D-SITE-5.
#
# REGRAS DO TEXTO (D-PLAY-6 e D-SITE-2):
#   · sem preço e sem número de minutos;
#   · UM plano só (D-TIER-17, 01/12/2026), pelo nome traduzido (D-INT-7):
#     Estrela Cadente, Shooting Star, Estrella Fugaz, Stella Cadente,
#     Sternschnuppe, Étoile Filante, Vallende Ster. Nunca "Lua" nem "Premium";
#   · grátis = 3 estórias (Dudu 01, Bebê Luca 01, Fernando 01 — D-TIER-32,
#     26/12/2026; a Dudu 01 entrou no lugar da Veloz 01), as 3 também em
#     movimento. Universo novo NÃO é grátis
#     automaticamente: nunca dizer "a primeira de cada personagem";
#   · estórias curtas: "a maioria se lê em até 5 minutos" (D-TIER-31). Não
#     dizer "todas" nem "de 2 a 5 minutos": 4 das 25 passam de 5 minutos;
#   · leitura em 8 idiomas; menus do app também nos 8 (D-INT, 26/11/2026);
#   · "história" no português, como no app desde o D-INT-8; a marca
#     "Na Mesma Estória" é a única "estória" que fica (D-SITE-9).
# =============================================================================

import html, json, re, urllib.parse
from pathlib import Path

SITE = Path(__file__).parent
APP = Path.home() / "projetos" / "Same-STORY"            # projeto do app no Mac
CATALOGO = APP / "assets" / "data" / "catalog.json"
PASTA_ESTORIAS = APP / "assets" / "stories"
PASTA_UNIVERSOS = APP / "universos"                      # personagens novos (D-UNI)
DOMINIO = "https://samestoryapp.com"
EMAIL = "contact@samestoryapp.com"

# =============================================================================
# LOJAS — os três interruptores do botão de baixar (D-SITE-8)
#
# Ficam AQUI, num lugar só. O gerar_paginas_estorias.py lê estes mesmos
# três (ele importa daqui; não copie para lá).
#
#   LINK_PLAY ....... o endereço do app na Google Play. O site acrescenta
#                     sozinho o idioma da página (&hl=) e, quando dá, o
#                     "bilhetinho" de onde a pessoa veio (&referrer=).
#   LINK_APP_STORE .. o endereço do app na App Store (iPhone). Vazio = o
#                     app ainda não está lá, e o botão da Apple não aparece.
#   APP_PUBLICADO ... False = a página fica como antes do lançamento, com
#                     "Avise-me quando lançar". True = os botões de baixar
#                     aparecem no lugar do "Avise-me".
#
# NO DIA DO LANÇAMENTO: mude APP_PUBLICADO para True, rode
#   python3 gerar_home.py   (e o gerar_paginas_estorias.py antes dele)
# e publique. O passo a passo está no README.md do site.
# =============================================================================
LINK_PLAY = "https://play.google.com/store/apps/details?id=com.samestoryapp.app"
LINK_APP_STORE = ""
APP_PUBLICADO = True

# =============================================================================
# EM BREVE — as estórias agendadas (D-SITE-10)
#
# Uma linha por estória que está "em breve" no app: o id e a data e hora
# de BRASÍLIA, EXATAMENTE as mesmas do comando
#   python3 scripts/publicar_estoria.py <id> --agendar "AAAA-MM-DD HH:MM"
# (confira com o situacao_estorias.py, no projeto do app).
#
# ESTÓRIA NOVA (que não está no catalog.json) NÃO precisa de linha aqui: o
# publicar_estoria.py anota a data ao lado da estória e o site a lê sozinho
# (D-UNI-13, ver carregar_estorias). Esta tabela é das estórias do lançamento.
#
# O que acontece no site: a capa ganha o selo "Em breve · 1 jan." e a página
# da estória ganha a frase "Chega ao app em 1 de janeiro de 2027". No dia e
# hora marcados, um script da página apaga os dois sozinho.
#
# DEPOIS DE CADA LIBERAÇÃO: apague a linha da estória daqui, rode o
# gerar_paginas_estorias.py e o gerar_home.py e publique (assim o HTML
# fica certo também para quem abre a página sem JavaScript).
# =============================================================================
EM_BREVE = {
    "fernando_o_lobisomem_vegano_05_e_o_resgate": "2027-01-01 07:00",
    "bebe_luca_zumbi_do_bem_06_festival_rock":    "2027-02-01 07:00",
    "dudu_06_vai_ao_medico":                      "2027-03-01 07:00",
}

# Os textos do "em breve" em cada idioma. {data} é preenchido pela função
# data_no_idioma(), mais abaixo, no formato de cada língua.
TEXTOS_EM_BREVE = {
    "pt":    dict(selo="Em breve",      linha="Chega ao app em {data}."),
    "pt_PT": dict(selo="Em breve",      linha="Chega à app a {data}."),
    "en":    dict(selo="Coming soon",   linha="Arrives in the app on {data}."),
    "es":    dict(selo="Muy pronto",    linha="Llega a la app el {data}."),
    "it":    dict(selo="In arrivo",     linha="Arriva nell'app il {data}."),
    "de":    dict(selo="Demnächst",     linha="Ab {data} in der App."),
    "fr":    dict(selo="Bientôt",       linha="Disponible dans l'app le {data}."),
    "nl":    dict(selo="Binnenkort",    linha="Vanaf {data} in de app."),
}

# Nomes dos meses: (curto, longo), de janeiro a dezembro, em cada idioma.
MESES = {
    "pt": [("jan.", "janeiro"), ("fev.", "fevereiro"), ("mar.", "março"), ("abr.", "abril"),
           ("mai.", "maio"), ("jun.", "junho"), ("jul.", "julho"), ("ago.", "agosto"),
           ("set.", "setembro"), ("out.", "outubro"), ("nov.", "novembro"), ("dez.", "dezembro")],
    "en": [("Jan", "January"), ("Feb", "February"), ("Mar", "March"), ("Apr", "April"),
           ("May", "May"), ("Jun", "June"), ("Jul", "July"), ("Aug", "August"),
           ("Sep", "September"), ("Oct", "October"), ("Nov", "November"), ("Dec", "December")],
    "es": [("ene.", "enero"), ("feb.", "febrero"), ("mar.", "marzo"), ("abr.", "abril"),
           ("may.", "mayo"), ("jun.", "junio"), ("jul.", "julio"), ("ago.", "agosto"),
           ("sept.", "septiembre"), ("oct.", "octubre"), ("nov.", "noviembre"), ("dic.", "diciembre")],
    "it": [("gen.", "gennaio"), ("feb.", "febbraio"), ("mar.", "marzo"), ("apr.", "aprile"),
           ("mag.", "maggio"), ("giu.", "giugno"), ("lug.", "luglio"), ("ago.", "agosto"),
           ("set.", "settembre"), ("ott.", "ottobre"), ("nov.", "novembre"), ("dic.", "dicembre")],
    "de": [("Jan.", "Januar"), ("Feb.", "Februar"), ("März", "März"), ("Apr.", "April"),
           ("Mai", "Mai"), ("Juni", "Juni"), ("Juli", "Juli"), ("Aug.", "August"),
           ("Sept.", "September"), ("Okt.", "Oktober"), ("Nov.", "November"), ("Dez.", "Dezember")],
    "fr": [("janv.", "janvier"), ("févr.", "février"), ("mars", "mars"), ("avr.", "avril"),
           ("mai", "mai"), ("juin", "juin"), ("juil.", "juillet"), ("août", "août"),
           ("sept.", "septembre"), ("oct.", "octobre"), ("nov.", "novembre"), ("déc.", "décembre")],
    "nl": [("jan.", "januari"), ("feb.", "februari"), ("mrt.", "maart"), ("apr.", "april"),
           ("mei", "mei"), ("jun.", "juni"), ("jul.", "juli"), ("aug.", "augustus"),
           ("sep.", "september"), ("okt.", "oktober"), ("nov.", "november"), ("dec.", "december")],
}
MESES["pt_PT"] = MESES["pt"]


def _data_de_brasilia(texto):
    """Transforma "2027-01-01 07:00" (hora de Brasília) numa data de verdade."""
    import datetime
    brasilia = datetime.timezone(datetime.timedelta(hours=-3))   # Brasília não tem horário de verão
    return datetime.datetime.strptime(texto, "%Y-%m-%d %H:%M").replace(tzinfo=brasilia)


def data_no_idioma(id_estoria, cod, longa=False):
    """A data de liberação escrita no jeito de cada idioma.
    Curta (selo da capa): "1 jan." · "Jan 1" · "1. Jan." · "1er janv."
    Longa (página da estória): "1 de janeiro de 2027" · "January 1, 2027"..."""
    d = _data_de_brasilia(EM_BREVE[id_estoria])
    curto, longo = MESES[cod][d.month - 1]
    dia = str(d.day)
    if cod == "fr" and d.day == 1:
        dia = "1er"          # em francês, o dia 1 é "1er"
    if cod == "it" and d.day == 1 and longa:
        dia = "1°"           # em italiano, por extenso, "1° gennaio"
    if not longa:
        if cod == "en":
            return f"{curto} {dia}"
        if cod == "de":
            return f"{dia}. {curto}"
        return f"{dia} {curto}"
    if cod in ("pt", "pt_PT", "es"):
        return f"{dia} de {longo} de {d.year}"
    if cod == "en":
        return f"{longo} {dia}, {d.year}"
    if cod == "de":
        return f"{dia}. {longo} {d.year}"
    return f"{dia} {longo} {d.year}"          # it, fr, nl


def hora_da_liberacao_utc(id_estoria):
    """A hora da liberação em UTC ("2027-01-01T10:00:00Z"), para o script da
    página saber quando apagar o selo, em qualquer fuso do mundo."""
    import datetime
    d = _data_de_brasilia(EM_BREVE[id_estoria]).astimezone(datetime.timezone.utc)
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


# O script que apaga o "em breve" quando a hora de liberar já passou
# (D-SITE-10). Tudo que tem data-ate="<hora UTC>" some depois dessa hora.
# Sem cookie e sem guardar nada: só compara com o relógio do navegador.
SCRIPT_EM_BREVE = """
<script>
// Em breve (D-SITE-10): apaga o selo e o aviso depois da hora de liberar.
(function () {
  var agora = Date.now();
  var itens = document.querySelectorAll('[data-ate]');
  for (var i = 0; i < itens.length; i++) {
    var ate = Date.parse(itens[i].getAttribute('data-ate'));
    if (!isNaN(ate) && agora >= ate) itens[i].parentNode.removeChild(itens[i]);
  }
})();
</script>"""

# =============================================================================
# IPHONE EM BREVE (D-CAMP-2) — a linha discreta embaixo dos botões do topo
#
# Leva à lista de espera, na página /baixar (gerar_baixar.py). O "#iphone" no
# fim do endereço avisa que a pessoa quer a lista: sem ele, quem tocasse na
# linha com um Android na mão seria mandado para a Play.
# Quando LINK_APP_STORE for preenchido, a linha some sozinha (o botão da App
# Store aparece no lugar).
# =============================================================================
LINK_LISTA_IPHONE = "/baixar/?origem=site#iphone"
TEXTOS_IPHONE = {
    "pt":    "No iPhone em breve · Avise-me",
    "pt_PT": "No iPhone em breve · Avisem-me",
    "en":    "Coming soon to iPhone · Notify me",
    "es":    "Muy pronto en iPhone · Avísame",
    "it":    "Presto su iPhone · Avvisami",
    "de":    "Bald auf dem iPhone · Benachrichtigen",
    "fr":    "Bientôt sur iPhone · Me prévenir",
    "nl":    "Binnenkort op iPhone · Houd me op de hoogte",
}

# Ordem dos idiomas na faixa de troca. O português de Portugal (pt_PT) vem
# logo depois do do Brasil (D-SITE-9).
ORDEM = ["pt", "pt_PT", "en", "es", "it", "de", "fr", "nl"]
# As páginas fixas (políticas, termos, exclusão de conta, crianças, "Sobre
# nós") existem só nestes 7: a versão de Portugal usa as do Brasil.
ORDEM_FIXAS = [c for c in ORDEM if c != "pt_PT"]
NOME_IDIOMA = {"pt": "Português (Brasil)", "pt_PT": "Português (Portugal)", "en": "English",
               "es": "Español", "it": "Italiano", "de": "Deutsch", "fr": "Français", "nl": "Nederlands"}
# A pasta de cada idioma no site: o português do Brasil fica na raiz (é o
# endereço que o app compartilha) e o de Portugal em "pt-pt" (com hífen e
# minúsculas, como se escreve em endereço de internet).
PASTA = {c: ("" if c == "pt" else "pt-pt" if c == "pt_PT" else c) for c in ORDEM}
CAMINHO = {c: (f"/{PASTA[c]}/" if PASTA[c] else "/") for c in ORDEM}   # endereço de cada página

# Arquivos das outras páginas do site, por idioma (já publicados).
ARQ = {
    "pt": dict(priv="privacidade.html", termos="termos.html", excluir="excluir-conta.html",
               criancas="privacidade-criancas.html", sobre="sobre.html"),
    "en": dict(priv="privacy.html", termos="terms.html", excluir="delete-account.html",
               criancas="privacy-kids.html", sobre="about.html"),
    "es": dict(priv="privacidad.html", termos="terminos.html", excluir="eliminar-cuenta.html",
               criancas="privacidad-ninos.html", sobre="acerca.html"),
    "it": dict(priv="informativa-privacy.html", termos="termini.html", excluir="elimina-account.html",
               criancas="privacy-bambini.html", sobre="chi-siamo.html"),
    "de": dict(priv="datenschutz.html", termos="nutzungsbedingungen.html", excluir="konto-loeschen.html",
               criancas="datenschutz-kinder.html", sobre="ueber-uns.html"),
    "fr": dict(priv="confidentialite.html", termos="conditions-utilisation.html", excluir="supprimer-compte.html",
               criancas="confidentialite-enfants.html", sobre="a-propos.html"),
    "nl": dict(priv="privacybeleid.html", termos="gebruiksvoorwaarden.html", excluir="account-verwijderen.html",
               criancas="privacy-kinderen.html", sobre="over-ons.html"),
}
# Portugal ainda não tem páginas fixas próprias: o rodapé leva às do Brasil.
ARQ["pt_PT"] = ARQ["pt"]

# Ordem dos personagens na página: primeiro os que têm estória grátis
# (Dudu, Bebê Luca e Fernando — D-TIER-32, 26/12/2026; o Dudu vem na frente
# porque a Dudu 01 é a primeira história do app, D-ONB-12). Os personagens NOVOS não entram
# aqui: vêm sozinhos da pasta universos/ do app, na frente destes (D-UNI-13).
PERSONAGENS = ["dudu", "bebe_luca", "fernando_o_lobisomem_vegano", "veloz", "homem_catenga"]

# =============================================================================
# VÍDEOS — um por idioma (D-SITE-6). O mesmo vídeo da Play Store, no YouTube.
# Idioma sem linha aqui usa o vídeo em português e mostra o aviso
# "vid_outro_idioma" ("por enquanto, o vídeo é em português").
#
# PARA COLOCAR O VÍDEO DE OUTRO IDIOMA (ex.: inglês):
#   1. publique o vídeo no YouTube como PÚBLICO e copie o código dele
#      (em youtu.be/64I3shAXxiQ, o código é 64I3shAXxiQ);
#   2. baixe a miniatura: https://i.ytimg.com/vi/<código>/maxresdefault.jpg
#      e salve como img/video-en.jpg;
#   3. copie a linha "pt" abaixo, troque "pt" por "en" e preencha os campos;
#   4. rode: python3 gerar_home.py
#
# Os campos:
#   id ......... o código do vídeo no YouTube
#   titulo ..... o título do vídeo no YouTube (vai na ficha do Google)
#   segundos ... a duração (aparece no título da faixa: "em 35 segundos")
#   publicado .. data e hora da publicação no YouTube (o Google pede)
#   idioma ..... a língua falada/escrita no vídeo
# =============================================================================
# Versão final da Play (14/12/2026): um vídeo por idioma, os 8 com 38 s.
# O inglês e o espanhol são os mesmos para todas as variantes da Play
# (en-US/en-GB e es-ES/es-419).
VIDEOS = {
    "pt":    dict(id="Qy7_-6vYR-Y", titulo="SameSTORY: ler juntos — histórias para pais e filhos, perto ou longe",
                  segundos=38, publicado="2026-12-10T20:17:47-08:00", idioma="pt-BR"),
    "pt_PT": dict(id="mAHuwJrjr8g", titulo="SameSTORY: ler juntos — histórias para pais e filhos, perto ou longe",
                  segundos=38, publicado="2026-12-10T20:17:44-08:00", idioma="pt-PT"),
    "en":    dict(id="CBGM9TOR-Fk", titulo="SameSTORY: Read Together — bedtime stories for parents and kids, near or far",
                  segundos=38, publicado="2026-12-10T12:59:32-08:00", idioma="en"),
    "es":    dict(id="eZeXfkx4Heo", titulo="SameSTORY: leer juntos — cuentos para padres e hijos, cerca o lejos",
                  segundos=38, publicado="2026-12-10T12:58:51-08:00", idioma="es"),
    "fr":    dict(id="N33lY_outxc", titulo="SameSTORY : lire ensemble — des histoires pour parents et enfants, de près ou de loin",
                  segundos=38, publicado="2026-12-10T12:58:48-08:00", idioma="fr"),
    "de":    dict(id="3X5i599tjfM", titulo="SameSTORY: Gemeinsam lesen – Geschichten für Eltern und Kinder, nah oder fern",
                  segundos=38, publicado="2026-12-10T12:58:45-08:00", idioma="de"),
    "it":    dict(id="WCcG52YzvfE", titulo="SameSTORY: leggere insieme — storie per genitori e figli, vicini o lontani",
                  segundos=38, publicado="2026-12-10T12:58:42-08:00", idioma="it"),
    "nl":    dict(id="M2pNqfkSKpQ", titulo="SameSTORY: samen lezen — verhalen voor ouders en kinderen, dichtbij of ver weg",
                  segundos=38, publicado="2026-12-10T12:58:40-08:00", idioma="nl"),
}

def video_de(cod):
    """O vídeo da página de um idioma: o dele, se existir; senão, o português.
    Devolve também se é o vídeo "do idioma" (para mostrar ou não o aviso)."""
    if cod in VIDEOS:
        return dict(VIDEOS[cod], miniatura=f"/img/video-{cod}.jpg"), True
    return dict(VIDEOS["pt"], miniatura="/img/video-pt.jpg"), False


# =============================================================================
# YOUTUBE — os dois canais (D-SITE-12)
#   @samestoryappbr ... português (do Brasil e de Portugal)
#   @samestoryapp ..... todos os outros idiomas (é o canal "padrão")
# Aparecem no rodapé, embaixo do vídeo e na ficha para o Google.
# =============================================================================
CANAL_YOUTUBE_PT = "https://www.youtube.com/@samestoryappbr"
CANAL_YOUTUBE_PADRAO = "https://www.youtube.com/@samestoryapp"
# Pinterest (21/12/2026): um perfil só, em inglês por enquanto, para todos os idiomas.
PERFIL_PINTEREST = "https://www.pinterest.com/samestoryapp"

def canal_youtube(cod):
    """O canal do YouTube que combina com o idioma da página."""
    return CANAL_YOUTUBE_PT if cod in ("pt", "pt_PT") else CANAL_YOUTUBE_PADRAO


# =============================================================================
# PARA IMPRIMIR (D-SITE-11) — a mesma galeria do app, no site
#
# Em palavras simples:
#   · página de colorir e caderno de atividades: de TODAS as histórias
#     publicadas, para todo mundo (D-COLOR-17);
#   · a história inteira: só das GRÁTIS (a das pagas fica só no app).
# A história "em breve" fica de fora até a hora dela (e até rodar os
# geradores de novo, como já se faz a cada liberação — D-SITE-10).
#
# Os arquivos são os do próprio app (assets/stories/<pasta>/), copiados
# pelo gerar_paginas_estorias.py para imprimir/<id>/. NADA disso pode
# morar dentro de /e/: o app do Android abre sozinho todo endereço que
# começa com /e/ (App Links), e o PDF nunca chegaria a abrir.
#
# A galeria tem um endereço por idioma, com a palavra que as pessoas
# buscam no Google ("páginas de colorir" é uma busca enorme):
# =============================================================================
SLUG_IMPRIMIR = {
    "pt": "colorir", "pt_PT": "colorir", "en": "coloring-pages", "es": "dibujos-para-colorear",
    "it": "disegni-da-colorare", "de": "malvorlagen", "fr": "coloriages", "nl": "kleurplaten",
}
# Endereço completo da galeria em cada idioma: /colorir/, /en/coloring-pages/...
CAMINHO_IMPRIMIR = {c: CAMINHO[c] + SLUG_IMPRIMIR[c] + "/" for c in ORDEM}


def ainda_em_breve(id_estoria):
    """Verdadeiro se a estória está agendada e a hora dela ainda não chegou."""
    import datetime
    if id_estoria not in EM_BREVE:
        return False
    return _data_de_brasilia(EM_BREVE[id_estoria]) > datetime.datetime.now(datetime.timezone.utc)


def arquivo_do_app(s, nome):
    """O caminho de um arquivo da estória dentro do projeto do app."""
    return PASTA_ESTORIAS / s["folder"] / nome


def itens_para_imprimir(s):
    """O que esta estória oferece para imprimir no site (D-SITE-11).
    Devolve um conjunto com "colorir", "atividades" e/ou "historia".
    Conjunto vazio = nada (estória de teste, ainda "em breve" ou sem arquivo).
    A regra (D-COLOR-17, 21/12/2026): colorir e atividades para TODAS as
    publicadas; o texto na íntegra só nas grátis (tier "free" no catálogo).
    O texto inteiro das pagas fica só no app, para quem assina."""
    if "dummy" in s["id"] or ainda_em_breve(s["id"]):
        return set()
    itens = set()
    if arquivo_do_app(s, "coloring.pdf").exists():
        itens.add("colorir")
    if arquivo_do_app(s, "atividades.pdf").exists():
        itens.add("atividades")
    if s.get("tier") == "free" and arquivo_do_app(s, "story_pt.json").exists():
        itens.add("historia")
    return itens


def imagem_de_colorir(s):
    """A miniatura do desenho de colorir (D-COLOR-16); sem ela, a capa."""
    if arquivo_do_app(s, "colorir_mini.webp").exists():
        return f"/imprimir/{s['id']}/colorir.webp"
    return f"/img/capas/{s['id']}.webp"


def caminho_ler(id_estoria, cod):
    """Endereço da história na íntegra: /ler/<id>/ no Brasil, /ler/<id>/en/..."""
    pasta = "" if cod == "pt" else "pt-pt" if cod == "pt_PT" else cod
    return f"/ler/{id_estoria}/{pasta}/" if pasta else f"/ler/{id_estoria}/"


def ordem_na_vitrine(s):
    """Ordem das estórias na galeria: personagem (na ordem da página
    principal; os novos, que vêm da nuvem, na frente) e depois o episódio."""
    cid = s["characterId"]
    return (PERSONAGENS.index(cid) if cid in PERSONAGENS else -1, cid, ordem(s))


# Os textos do "Para imprimir" em cada idioma. Os nomes dos itens são os
# MESMOS do app (ARB: imprimirEntradaTitulo, colorirTitulo, imprimirAtividades,
# imprimirHistoria, imprimirCurto*). Uma diferença de propósito: o caderno é
# "labirinto, quebra-cabeça e mais" — o ARB ainda fala em "sequência", que
# saiu do caderno (D-COLOR-14).
TEXTOS_IMPRIMIR = {
"pt": dict(
  titulo="Para imprimir",
  colorir="Página de colorir", colorir_sub="Um desenho da história para pintar",
  atividades="Caderno de atividades", atividades_sub="Labirinto, quebra-cabeça e mais, para fazer com lápis e tesoura",
  historia="A história para ler no papel", historia_sub="O texto completo, com a capa. Gasta pouca tinta.",
  c_colorir="Colorir", c_atividades="Atividades", c_historia="História", imprimir="Imprimir",
  gal_title="Páginas de colorir grátis para imprimir · SameSTORY",
  gal_desc="Páginas de colorir e cadernos de atividades grátis de todas as histórias do SameSTORY, para imprimir em casa. As 3 histórias grátis também têm o texto completo.",
  gal_intro="Os desenhos e os cadernos de atividades de todas as histórias do SameSTORY, de graça, para imprimir em casa. É só tocar, imprimir e separar os lápis de cor. Sem cadastro e sem precisar do app.",
  gratis_h2="3 histórias grátis, completas",
  gratis_p="Além da página de colorir e do caderno de atividades, estas têm o texto inteiro, para ler em voz alta ou imprimir.",
  grade_h2="Colorir e atividades de todas as histórias", grade_p="Toque no desenho para abrir a página de colorir, ou em “Atividades” para o caderno (PDF, folha A4).",
  app_h2="Depois de colorir, leiam juntos.",
  app_p="No app SameSTORY, você lê em voz alta e a criança acompanha as ilustrações: lado a lado, no mesmo aparelho, ou cada um no seu, de qualquer distância.",
  ler_title="{titulo} — história completa",
  ler_desc="O texto completo de “{titulo}”, do SameSTORY, para ler em voz alta ou imprimir.",
  ler_nota="O texto completo, com a capa, para ler em voz alta. Para gastar pouca tinta, as ilustrações ficam no app.",
  sobre="Sobre esta história",
  home_sob="🖍️ Para imprimir", home_h2="Páginas de colorir e atividades grátis, de todas as histórias.",
  home_p="Imprima em casa, sem cadastro e sem precisar do app: o desenho de cada história, para a criança colorir, e um caderno de atividades com labirinto, quebra-cabeça e mais. As 3 histórias grátis também têm o texto completo para ler no papel.",
  home_btn="Ver tudo para imprimir",
  yt_canal="Mais vídeos no nosso canal do YouTube",
  faq_q="Tenho iPhone. Posso usar?",
  faq_a="Hoje o app é só para Android. Mas qualquer aparelho, inclusive o iPhone, abre aqui no site as páginas de colorir e os cadernos de atividades de todas as histórias, e também o texto completo das 3 histórias grátis, para imprimir ou ler em voz alta.",
),
"pt_PT": dict(
  titulo="Para imprimir",
  colorir="Página para colorir", colorir_sub="Um desenho da história para pintar",
  atividades="Caderno de atividades", atividades_sub="Labirinto, puzzle e mais, para fazer com lápis e tesoura",
  historia="A história para ler em papel", historia_sub="O texto completo, com a capa. Gasta pouca tinta.",
  c_colorir="Colorir", c_atividades="Atividades", c_historia="História", imprimir="Imprimir",
  gal_title="Páginas para colorir grátis para imprimir · SameSTORY",
  gal_desc="Páginas para colorir e cadernos de atividades grátis de todas as histórias do SameSTORY, para imprimir em casa. As 3 histórias grátis têm também o texto completo.",
  gal_intro="Os desenhos e os cadernos de atividades de todas as histórias do SameSTORY, de graça, para imprimir em casa. Basta tocar, imprimir e preparar os lápis de cor. Sem registo e sem precisar da app.",
  gratis_h2="3 histórias grátis, completas",
  gratis_p="Além da página para colorir e do caderno de atividades, estas têm o texto inteiro, para ler em voz alta ou imprimir.",
  grade_h2="Colorir e atividades de todas as histórias", grade_p="Toque no desenho para abrir a página para colorir, ou em «Atividades» para o caderno (PDF, folha A4).",
  app_h2="Depois de colorir, leiam juntos.",
  app_p="Na app SameSTORY, o adulto lê em voz alta e a criança acompanha as ilustrações: lado a lado, no mesmo aparelho, ou cada um no seu, a qualquer distância.",
  ler_title="{titulo} — história completa",
  ler_desc="O texto completo de «{titulo}», do SameSTORY, para ler em voz alta ou imprimir.",
  ler_nota="O texto completo, com a capa, para ler em voz alta. Para gastar pouca tinta, as ilustrações ficam na app.",
  sobre="Sobre esta história",
  home_sob="🖍️ Para imprimir", home_h2="Páginas para colorir e atividades grátis, de todas as histórias.",
  home_p="Imprima em casa, sem registo e sem precisar da app: o desenho de cada história, para a criança colorir, e um caderno de atividades com labirinto, puzzle e mais. As 3 histórias grátis têm também o texto completo para ler em papel.",
  home_btn="Ver tudo para imprimir",
  yt_canal="Mais vídeos no nosso canal do YouTube",
  faq_q="Tenho iPhone. Posso usar?",
  faq_a="Para já, a app é só para Android. Mas qualquer aparelho, incluindo o iPhone, abre aqui no site as páginas para colorir e os cadernos de atividades de todas as histórias, e também o texto completo das 3 histórias grátis, para imprimir ou ler em voz alta.",
),
"en": dict(
  titulo="Printables",
  colorir="Coloring page", colorir_sub="A picture from the story to color in",
  atividades="Activity book", atividades_sub="A maze, a jigsaw puzzle and more, for pencil and scissors",
  historia="The story to read on paper", historia_sub="The full text, with the cover. Uses little ink.",
  c_colorir="Coloring", c_atividades="Activities", c_historia="Story", imprimir="Print",
  gal_title="Free printable coloring pages · SameSTORY",
  gal_desc="Free coloring pages and activity books from every SameSTORY story, to print at home. The 3 free stories also come with the full text.",
  gal_intro="The pictures and activity books from every SameSTORY story, free to print at home. Just tap, print and grab the crayons. No sign-up, no app needed.",
  gratis_h2="3 free stories, complete",
  gratis_p="Besides the coloring page and the activity book, these come with the full text, to read aloud or print.",
  grade_h2="Coloring and activities for every story", grade_p="Tap a picture to open the coloring page, or “Activities” for the activity book (PDF, A4 page).",
  app_h2="After coloring, read together.",
  app_p="In the SameSTORY app, you read aloud and your child follows the illustrations: side by side on one device, or each on their own, from any distance.",
  ler_title="{titulo} — full story",
  ler_desc="The full text of “{titulo}”, from SameSTORY, to read aloud or print.",
  ler_nota="The full text, with the cover, to read aloud. To save ink, the illustrations stay in the app.",
  sobre="About this story",
  home_sob="🖍️ Printables", home_h2="Free coloring pages and activities from every story.",
  home_p="Print them at home, with no sign-up and no app needed: a picture from each story for your child to color in, plus an activity book with a maze, a jigsaw puzzle and more. The 3 free stories also come with the full text to read on paper.",
  home_btn="See all printables",
  yt_canal="More videos on our YouTube channel",
  faq_q="I have an iPhone. Can I use it?",
  faq_a="For now, the app is Android only. But any device, iPhone included, can open the coloring pages and activity books from every story right here on the website, plus the full text of the 3 free stories, to print or read aloud.",
),
"es": dict(
  titulo="Para imprimir",
  colorir="Página para colorear", colorir_sub="Un dibujo de la historia para pintar",
  atividades="Cuaderno de actividades", atividades_sub="Un laberinto, un rompecabezas y más, para hacer con lápiz y tijeras",
  historia="La historia para leer en papel", historia_sub="El texto completo, con la portada. Gasta poca tinta.",
  c_colorir="Colorear", c_atividades="Actividades", c_historia="Historia", imprimir="Imprimir",
  gal_title="Dibujos para colorear gratis para imprimir · SameSTORY",
  gal_desc="Dibujos para colorear y cuadernos de actividades gratis de todos los cuentos de SameSTORY, para imprimir en casa. Los 3 cuentos gratuitos también tienen el texto completo.",
  gal_intro="Los dibujos y los cuadernos de actividades de todos los cuentos de SameSTORY, gratis, para imprimir en casa. Solo toca, imprime y saca los lápices de colores. Sin registro y sin necesidad de la app.",
  gratis_h2="3 cuentos gratis, completos",
  gratis_p="Además del dibujo para colorear y del cuaderno de actividades, estos tienen el texto entero, para leer en voz alta o imprimir.",
  grade_h2="Colorear y actividades de todos los cuentos", grade_p="Toca el dibujo para abrir la página para colorear, o «Actividades» para el cuaderno (PDF, hoja A4).",
  app_h2="Después de colorear, a leer juntos.",
  app_p="En la app SameSTORY, tú lees en voz alta y el niño sigue las ilustraciones: juntos en el mismo dispositivo o cada uno en el suyo, a cualquier distancia.",
  ler_title="{titulo} — cuento completo",
  ler_desc="El texto completo de «{titulo}», de SameSTORY, para leer en voz alta o imprimir.",
  ler_nota="El texto completo, con la portada, para leer en voz alta. Para gastar poca tinta, las ilustraciones se quedan en la app.",
  sobre="Sobre este cuento",
  home_sob="🖍️ Para imprimir", home_h2="Dibujos para colorear y actividades gratis, de todos los cuentos.",
  home_p="Imprímelos en casa, sin registro y sin necesidad de la app: un dibujo de cada cuento para que el niño lo coloree y un cuaderno de actividades con laberinto, rompecabezas y más. Los 3 cuentos gratuitos también tienen el texto completo para leer en papel.",
  home_btn="Ver todo para imprimir",
  yt_canal="Más vídeos en nuestro canal de YouTube",
  faq_q="Tengo iPhone. ¿Puedo usarlo?",
  faq_a="Por ahora, la app es solo para Android. Pero cualquier dispositivo, iPhone incluido, puede abrir aquí en la web los dibujos para colorear y los cuadernos de actividades de todos los cuentos, y también el texto completo de los 3 cuentos gratuitos, para imprimir o leer en voz alta.",
),
"it": dict(
  titulo="Da stampare",
  colorir="Pagina da colorare", colorir_sub="Un disegno della storia da colorare",
  atividades="Quaderno di attività", atividades_sub="Un labirinto, un puzzle e altro, con matita e forbici",
  historia="La storia da leggere su carta", historia_sub="Il testo completo, con la copertina. Consuma poco inchiostro.",
  c_colorir="Colorare", c_atividades="Attività", c_historia="Storia", imprimir="Stampa",
  gal_title="Disegni da colorare gratis da stampare · SameSTORY",
  gal_desc="Disegni da colorare e quaderni di attività gratis di tutte le storie di SameSTORY, da stampare a casa. Le 3 storie gratuite hanno anche il testo completo.",
  gal_intro="I disegni e i quaderni di attività di tutte le storie di SameSTORY, gratis, da stampare a casa. Basta toccare, stampare e tirare fuori i pastelli. Senza registrazione e senza bisogno dell'app.",
  gratis_h2="3 storie gratis, complete",
  gratis_p="Oltre al disegno da colorare e al quaderno di attività, hanno il testo intero, da leggere ad alta voce o stampare.",
  grade_h2="Disegni e attività di tutte le storie", grade_p="Tocca il disegno per aprire la pagina da colorare, o «Attività» per il quaderno (PDF, foglio A4).",
  app_h2="Dopo aver colorato, leggete insieme.",
  app_p="Nell'app SameSTORY tu leggi ad alta voce e il bambino segue le illustrazioni: vicini sullo stesso dispositivo o ognuno sul suo, a qualsiasi distanza.",
  ler_title="{titulo} — storia completa",
  ler_desc="Il testo completo di «{titulo}», di SameSTORY, da leggere ad alta voce o stampare.",
  ler_nota="Il testo completo, con la copertina, da leggere ad alta voce. Per risparmiare inchiostro, le illustrazioni restano nell'app.",
  sobre="Su questa storia",
  home_sob="🖍️ Da stampare", home_h2="Disegni da colorare e attività gratis, di tutte le storie.",
  home_p="Stampali a casa, senza registrazione e senza bisogno dell'app: un disegno di ogni storia da far colorare al bambino e un quaderno di attività con labirinto, puzzle e altro. Le 3 storie gratuite hanno anche il testo completo da leggere su carta.",
  home_btn="Vedi tutto da stampare",
  yt_canal="Altri video sul nostro canale YouTube",
  faq_q="Ho un iPhone. Posso usarla?",
  faq_a="Per ora l'app è solo per Android. Ma qualsiasi dispositivo, iPhone compreso, può aprire qui sul sito i disegni da colorare e i quaderni di attività di tutte le storie, e anche il testo completo delle 3 storie gratuite, da stampare o leggere ad alta voce.",
),
"de": dict(
  titulo="Zum Ausdrucken",
  colorir="Ausmalbild", colorir_sub="Ein Bild aus der Geschichte zum Ausmalen",
  atividades="Rätselheft", atividades_sub="Ein Labyrinth, ein Puzzle und mehr, für Stift und Schere",
  historia="Die Geschichte zum Vorlesen auf Papier", historia_sub="Der ganze Text mit dem Titelbild. Spart Tinte.",
  c_colorir="Ausmalen", c_atividades="Rätsel", c_historia="Geschichte", imprimir="Drucken",
  gal_title="Kostenlose Malvorlagen zum Ausdrucken · SameSTORY",
  gal_desc="Kostenlose Malvorlagen und Rätselhefte zu allen Geschichten von SameSTORY, zum Ausdrucken zu Hause. Zu den 3 kostenlosen Geschichten gibt es auch den ganzen Text.",
  gal_intro="Die Bilder und Rätselhefte aller SameSTORY-Geschichten, kostenlos zum Ausdrucken zu Hause. Einfach antippen, ausdrucken und die Buntstifte holen. Ohne Anmeldung und ohne App.",
  gratis_h2="3 kostenlose Geschichten, vollständig",
  gratis_p="Neben dem Ausmalbild und dem Rätselheft gibt es dazu den ganzen Text, zum Vorlesen oder Ausdrucken.",
  grade_h2="Ausmalen und Rätsel zu allen Geschichten", grade_p="Tippen Sie auf ein Bild, um das Ausmalbild zu öffnen, oder auf „Rätsel“ für das Rätselheft (PDF, A4-Seite).",
  app_h2="Nach dem Ausmalen gemeinsam lesen.",
  app_p="In der App SameSTORY lesen Sie vor und Ihr Kind verfolgt die Bilder: nebeneinander auf einem Gerät oder jeder auf seinem, aus jeder Entfernung.",
  ler_title="{titulo} – die ganze Geschichte",
  ler_desc="Der vollständige Text von „{titulo}“ von SameSTORY, zum Vorlesen oder Ausdrucken.",
  ler_nota="Der ganze Text mit dem Titelbild, zum Vorlesen. Um Tinte zu sparen, bleiben die Bilder in der App.",
  sobre="Über diese Geschichte",
  home_sob="🖍️ Zum Ausdrucken", home_h2="Kostenlose Malvorlagen und Rätsel zu allen Geschichten.",
  home_p="Zum Ausdrucken zu Hause, ohne Anmeldung und ohne App: ein Bild aus jeder Geschichte zum Ausmalen und ein Rätselheft mit Labyrinth, Puzzle und mehr. Zu den 3 kostenlosen Geschichten gibt es außerdem den ganzen Text zum Lesen auf Papier.",
  home_btn="Alles zum Ausdrucken ansehen",
  yt_canal="Mehr Videos auf unserem YouTube-Kanal",
  faq_q="Ich habe ein iPhone. Kann ich es nutzen?",
  faq_a="Die App gibt es vorerst nur für Android. Aber jedes Gerät, auch das iPhone, kann hier auf der Website die Malvorlagen und Rätselhefte zu allen Geschichten öffnen, dazu den ganzen Text der 3 kostenlosen Geschichten, zum Ausdrucken oder Vorlesen.",
),
"fr": dict(
  titulo="À imprimer",
  colorir="Page à colorier", colorir_sub="Un dessin de l'histoire à colorier",
  atividades="Cahier d'activités", atividades_sub="Un labyrinthe, un puzzle et plus encore, au crayon et aux ciseaux",
  historia="L'histoire à lire sur papier", historia_sub="Le texte complet, avec la couverture. Peu d'encre.",
  c_colorir="Coloriage", c_atividades="Activités", c_historia="Histoire", imprimir="Imprimer",
  gal_title="Coloriages gratuits à imprimer · SameSTORY",
  gal_desc="Des coloriages et des cahiers d'activités gratuits de toutes les histoires SameSTORY, à imprimer à la maison. Les 3 histoires gratuites ont aussi le texte complet.",
  gal_intro="Les dessins et les cahiers d'activités de toutes les histoires SameSTORY, gratuits, à imprimer à la maison. Touchez, imprimez et sortez les crayons de couleur. Sans inscription et sans l'application.",
  gratis_h2="3 histoires gratuites, complètes",
  gratis_p="En plus du coloriage et du cahier d'activités, elles ont le texte entier, à lire à voix haute ou à imprimer.",
  grade_h2="Coloriages et activités de toutes les histoires", grade_p="Touchez un dessin pour ouvrir le coloriage, ou « Activités » pour le cahier (PDF, page A4).",
  app_h2="Après le coloriage, lisez ensemble.",
  app_p="Dans l'application SameSTORY, vous lisez à voix haute et votre enfant suit les illustrations : côte à côte sur un seul appareil, ou chacun sur le sien, à toute distance.",
  ler_title="{titulo} — l'histoire complète",
  ler_desc="Le texte complet de « {titulo} », de SameSTORY, à lire à voix haute ou à imprimer.",
  ler_nota="Le texte complet, avec la couverture, à lire à voix haute. Pour économiser l'encre, les illustrations restent dans l'application.",
  sobre="À propos de cette histoire",
  home_sob="🖍️ À imprimer", home_h2="Des coloriages et des activités gratuits pour toutes les histoires.",
  home_p="À imprimer à la maison, sans inscription et sans l'application : un dessin de chaque histoire à colorier et un cahier d'activités avec labyrinthe, puzzle et plus encore. Les 3 histoires gratuites ont aussi le texte complet à lire sur papier.",
  home_btn="Voir tout ce qui est à imprimer",
  yt_canal="Plus de vidéos sur notre chaîne YouTube",
  faq_q="J'ai un iPhone. Puis-je l'utiliser ?",
  faq_a="Pour l'instant, l'application existe seulement sur Android. Mais n'importe quel appareil, iPhone compris, peut ouvrir ici, sur le site, les coloriages et les cahiers d'activités de toutes les histoires, ainsi que le texte complet des 3 histoires gratuites, à imprimer ou à lire à voix haute.",
),
"nl": dict(
  titulo="Om te printen",
  colorir="Kleurplaat", colorir_sub="Een tekening uit het verhaal om in te kleuren",
  atividades="Doeboek", atividades_sub="Een doolhof, een legpuzzel en meer, voor potlood en schaar",
  historia="Het verhaal om voor te lezen op papier", historia_sub="De volledige tekst, met de omslag. Gebruikt weinig inkt.",
  c_colorir="Kleuren", c_atividades="Puzzels", c_historia="Verhaal", imprimir="Afdrukken",
  gal_title="Gratis kleurplaten om te printen · SameSTORY",
  gal_desc="Gratis kleurplaten en doeboeken van alle verhalen van SameSTORY, om thuis te printen. Bij de 3 gratis verhalen hoort ook de volledige tekst.",
  gal_intro="De tekeningen en doeboeken van alle SameSTORY-verhalen, gratis om thuis te printen. Tik, print en pak de kleurpotloden. Zonder account en zonder de app.",
  gratis_h2="3 gratis verhalen, compleet",
  gratis_p="Naast de kleurplaat en het doeboek hebben deze de hele tekst, om hardop voor te lezen of te printen.",
  grade_h2="Kleurplaten en puzzels van alle verhalen", grade_p="Tik op een tekening om de kleurplaat te openen, of op ‘Puzzels’ voor het doeboek (pdf, A4-pagina).",
  app_h2="Na het kleuren samen lezen.",
  app_p="In de app SameSTORY lees jij hardop voor en volgt je kind de illustraties: naast elkaar op één apparaat, of ieder op het zijne, op elke afstand.",
  ler_title="{titulo} — het hele verhaal",
  ler_desc="De volledige tekst van ‘{titulo}’, van SameSTORY, om hardop voor te lezen of te printen.",
  ler_nota="De volledige tekst, met de omslag, om hardop voor te lezen. Om inkt te sparen, blijven de illustraties in de app.",
  sobre="Over dit verhaal",
  home_sob="🖍️ Om te printen", home_h2="Gratis kleurplaten en puzzels van alle verhalen.",
  home_p="Thuis te printen, zonder account en zonder de app: een tekening uit elk verhaal om in te kleuren en een doeboek met doolhof, legpuzzel en meer. Bij de 3 gratis verhalen hoort ook de volledige tekst om op papier te lezen.",
  home_btn="Alles om te printen bekijken",
  yt_canal="Meer video's op ons YouTube-kanaal",
  faq_q="Ik heb een iPhone. Kan ik het gebruiken?",
  faq_a="De app is voorlopig alleen voor Android. Maar elk apparaat, ook de iPhone, kan hier op de website de kleurplaten en doeboeken van alle verhalen openen, en ook de volledige tekst van de 3 gratis verhalen, om te printen of hardop voor te lezen.",
),
}

# Mais textos do "Para imprimir", numa tabela curta por idioma:
#   todas ...... o botão do PDF com todas as folhas (o mesmo texto do app, ARB imprimirTodas)
#   paginas .... "22 páginas", escrito ao lado do botão junto com o tamanho
#   virgula .... o separador decimal do idioma ("1,5 MB" × "1.5 MB")
#   mb ......... a abreviação de megabyte (em francês, "Mo")
#   selo_topo .. o selo verde do topo da página principal, que leva à seção
for _c, (_todas, _paginas, _virgula, _mb, _selo) in {
    "pt":    ("Imprimir todas as páginas de colorir", "{n} páginas", ",", "MB", "🖍️ Páginas de colorir grátis"),
    "pt_PT": ("Imprimir todas as páginas para colorir", "{n} páginas", ",", "MB", "🖍️ Páginas para colorir grátis"),
    "en":    ("Print all coloring pages", "{n} pages", ".", "MB", "🖍️ Free coloring pages"),
    "es":    ("Imprimir todas las páginas para colorear", "{n} páginas", ",", "MB", "🖍️ Dibujos para colorear gratis"),
    "it":    ("Stampa tutti i disegni da colorare", "{n} pagine", ",", "MB", "🖍️ Disegni da colorare gratis"),
    "de":    ("Alle Malvorlagen drucken", "{n} Seiten", ",", "MB", "🖍️ Kostenlose Malvorlagen"),
    "fr":    ("Imprimer tous les coloriages", "{n} pages", ",", "Mo", "🖍️ Coloriages gratuits"),
    "nl":    ("Alle kleurplaten printen", "{n} pagina's", ",", "MB", "🖍️ Gratis kleurplaten"),
}.items():
    TEXTOS_IMPRIMIR[_c].update(todas=_todas, paginas=_paginas, virgula=_virgula, mb=_mb, selo_topo=_selo)

# O PDF com TODAS as folhas de colorir (D-SITE-11, item 7). Quem o monta é o
# gerar_paginas_estorias.py; a página principal só lê o tamanho dele.
ARQUIVO_TODAS = SITE / "imprimir" / "samestoryapp-colorir.pdf"
ENDERECO_TODAS = "/imprimir/samestoryapp-colorir.pdf"


def resumo_todas(cod, quantas):
    """ "22 páginas · 1,5 MB", no jeito do idioma. None se o PDF não existe
    (sem a biblioteca pypdf, o gerador não o monta e o botão some)."""
    if not ARQUIVO_TODAS.exists():
        return None
    TI = TEXTOS_IMPRIMIR[cod]
    mb = f"{ARQUIVO_TODAS.stat().st_size / 1_000_000:.1f}".replace(".", TI["virgula"])
    return f'{TI["paginas"].format(n=quantas)} · {mb} {TI["mb"]}'


def faq_da_pagina(cod):
    """As perguntas da página: as do TEXTOS e, antes da última, a do iPhone
    (D-SITE-11). A tela e a ficha do Google usam esta mesma lista."""
    faq, TI = TEXTOS[cod]["faq"], TEXTOS_IMPRIMIR[cod]
    return faq[:-1] + [(TI["faq_q"], TI["faq_a"])] + faq[-1:]

# =============================================================================
# TEXTOS — tudo o que aparece na tela, em cada idioma.
# Nomes dos personagens: os mesmos dos títulos das estórias em cada idioma.
# =============================================================================
TEXTOS = {
# ----------------------------------------------------------------- PORTUGUÊS
"pt": dict(
  html_lang="pt-BR", og_locale="pt_BR",
  title='Histórias infantis para ler juntos, perto ou à distância | SameSTORY',
  description='Histórias infantis curtas para ler com seu filho na hora de dormir: lado a lado ou cada um no seu aparelho, na mesma página, de qualquer distância. Voz e vídeo grátis e ilimitados.',
  og_title="SameSTORY — Ler juntos, mesmo distantes",
  og_desc='Você lê em voz alta e seu filho acompanha as ilustrações: juntinhos no mesmo aparelho ou cada um no seu, na mesma página, de qualquer distância. Voz e vídeo grátis e ilimitados.',
  og_alt="Um pai lê no celular dele e o filho, na cama, acompanha a mesma história no dele",
  org_desc='Aplicativo de leitura compartilhada entre um adulto e uma criança, lado a lado ou em aparelhos diferentes, em tempo real.',
  app_desc='O adulto lê a história em voz alta e a criança acompanha as ilustrações: lado a lado no mesmo aparelho, ou sincronizadas no aparelho dela, em tempo real, a qualquer distância.',
  offer_desc="Três histórias são gratuitas, e a chamada de voz e vídeo é grátis e ilimitada. O plano de assinatura Estrela Cadente libera o catálogo completo, com as ilustrações em movimento.",
  idiomas_rotulo="Idioma",
  h1='Leia histórias com o seu filho, lado a lado ou mesmo estando longe.',
  chamada='Você lê em voz alta e ele acompanha as ilustrações. Juntinhos, num aparelho só — ou cada um no seu, na mesma página, no mesmo instante, de qualquer distância.',
  btn_avisar="Avise-me quando lançar", btn_como="Ver como funciona",
  # Botões das lojas (D-SITE-8): o texto oficial dos selos. Só aparecem com APP_PUBLICADO = True.
  btn_play='Disponível no Google Play', btn_app_store='Baixar na App Store',
  nota="Android · 3 histórias grátis · histórias curtas · voz e vídeo grátis e ilimitados · a criança não cria conta",
  heroi_alt="Um pai lê uma história no celular e o filho acompanha as ilustrações no celular dele",
  vid_sob='Veja como é', vid_h2='A hora da história, mesmo de longe — em {seg} segundos.',
  vid_play='Assistir ao vídeo', vid_nota='Ao tocar, o vídeo abre pelo YouTube.',
  vid_outro_idioma='',   # aparece só quando o vídeo não é do idioma da página
  como_sob="Como funciona", como_h2='Duas formas de ler juntos.',
  formas=[
    ('📱 Um aparelho', 'Lado a lado', 'No mesmo celular ou tablet, pertinho: a ilustração ocupa a tela e o texto aparece embaixo, como legenda, para você ler em voz alta. Não precisa vincular nada — é abrir e ler.', 'Pai e filho abraçados, lendo no mesmo celular'),
    ('📱📱 Dois aparelhos', 'À distância', 'Um código de 6 caracteres ou um QR liga o celular ou tablet da criança à sua conta, uma vez só. Cada página que você vira aparece na hora do outro lado, com a sua voz ao vivo, e o seu rosto se quiser, pela chamada grátis do app — ou pelo telefone.', 'Pai e filho, cada um com um celular, conectados'),
  ],
  como_nota='Começaram lado a lado e a criança pegou o tablet dela? A leitura passa para os dois aparelhos sozinha, na mesma página.',
  # Voz e vídeo grátis e ilimitados (D-SITE-7)
  voz_sob='Chamada de voz e vídeo', voz_h2='Leia olhando nos olhos dele. De graça e sem limite.',
  voz_p='Durante a leitura, você liga a chamada de voz com um toque, e o vídeo com outro: ele ouve a sua voz e vê o seu rosto num cantinho da tela, enquanto as ilustrações seguem a página que você vira.',
  voz_itens=[
    ('Grátis e ilimitada', 'Voz e vídeo sem limite de minutos, em qualquer plano, inclusive no gratuito. Ligue sempre que quiser, enquanto vocês usam o app.'),
    ('Só você liga e desliga', 'A criança não tem botão de câmera e sempre se vê num cantinho da tela quando a câmera está ligada.'),
    ('Ninguém grava, nem nós', 'A voz e a imagem vão direto de um aparelho ao outro, criptografadas. Nada fica guardado depois.'),
  ],
  mov_sob="✨ Em movimento", mov_h2="As ilustrações ganham vida — e a voz continua sendo a sua.",
  mov_p="Nas histórias marcadas com ✨, a ilustração não fica parada esperando. Ela respira: a câmera se aproxima devagar, a cena se abre. A criança acompanha do outro lado como se fosse um pequeno filme — só que quem conta é você, ao vivo.",
  mov_lista=["O movimento é <strong>sempre mudo</strong>. Nenhuma narração artificial entra na sua leitura.",
             "Você continua no comando: a cena só avança quando você vira a página.",
             "Se a internet estiver ruim, a história cai para a versão parada sozinha e a leitura não trava."],
  mov_nota="O movimento faz parte do plano Estrela Cadente. As 3 histórias gratuitas já vêm com ele.",
  cap_classico="Clássico", cap_mov="Em movimento", selo_mov="✨ Em movimento", selo_gratis="Grátis",
  mov_alt="Capa da Bebê Luca 01, parada e em movimento",
  quem_sob="Para quem é", quem_h2='Feito para quem ama uma criança — pertinho ou longe na hora de dormir.',
  quem=[('Na hora de dormir, juntinhos', 'No mesmo celular, abraçados na cama: a ilustração enche a tela e o texto fica embaixo, para você ler sem soltar o abraço.'),
        ('Na mesma casa, em quartos diferentes', 'Você no sofá, ele já deitado na cama dele: cada um no seu aparelho, a mesma história, a sua voz chegando pela chamada do app.'),
        ("Quem viaja a trabalho", "Você está em outro estado, num quarto de hotel, e a hora de dormir chegou. A leitura da noite acontece do mesmo jeito."),
        ("Avós que moram longe", "A vó lê, o neto vê as ilustrações e o rosto dela num cantinho da tela. Sem precisar segurar o telefone apontado para o livro."),
        ("Pais e mães separados", "Nas noites em que a criança está na outra casa, a leitura continua sendo um ritual seu — não uma ausência."),
        ("Família em outro país", "As histórias podem ser lidas em 8 idiomas. O adulto escolhe o idioma da leitura, e a criança acompanha as mesmas ilustrações.")],
  est_sob="Histórias", est_h2="Histórias infantis originais, escritas e ilustradas para este app.",
  est_p="Nada de conteúdo genérico: cada personagem nasceu aqui. São histórias curtas para dormir ou para qualquer pausa do dia: a maioria se lê em até 5 minutos. Toque numa capa para ver a história.",
  parte_de="Parte {p} de {t}", fila_rotulo="Histórias de",
  personagens={
    "bebe_luca": ("Bebê Luca, o Zumbi do Bem", "Um zumbinho não tão doce que só quer fazer o bem, às vezes."),
    "veloz": ("Veloz, a Tartaruga Ligeira", "A tartaruga que descobriu a sua própria velocidade."),
    "fernando_o_lobisomem_vegano": ("Fernando, o Lobisomem Vegano", "Um lobisomem apaixonado por beterrabas e pelo meio ambiente."),
    "dudu": ("Dudu, o Menino do Contra", "O menino que diz não pra tudo… até descobrir o sim."),
    "homem_catenga": ("O Homem Catenga", "O herói do sertão alagoano."),
  },
  faq_sob="Perguntas frequentes", faq_h2="O que as pessoas perguntam antes de baixar.",
  faq=[
    ("Como o SameSTORY funciona à distância?", "Você abre a história no seu celular e vira as páginas normalmente enquanto lê em voz alta. O celular da criança acompanha e mostra a ilustração da mesma página, no mesmo instante, mesmo que vocês estejam em cidades diferentes."),
    ('Dá para ler junto, no mesmo aparelho?', 'Sim. Lado a lado, basta um celular ou tablet: a ilustração ocupa a tela e o texto aparece embaixo, como legenda, para o adulto ler em voz alta. Se a criança quiser acompanhar no aparelho dela, é só vincular, e a leitura passa para os dois sozinha.'),
    ("A voz é gravada ou é uma narração automática?", "Nenhuma das duas. A voz é a sua, ao vivo. O SameSTORY não usa narração artificial e não grava o áudio nem o vídeo da chamada em nenhum momento."),
    ("A criança precisa criar uma conta?", "Não. Só o adulto responsável tem conta. O aparelho da criança é vinculado por um código e não pede nome, e-mail, senha nem qualquer dado pessoal."),
    ("É gratuito?", "Três histórias são gratuitas, completas, sem prazo e também em movimento. O catálogo completo, com as ilustrações em movimento, fica no plano de assinatura Estrela Cadente, que o adulto pode cancelar quando quiser pela Google Play. A chamada de voz e vídeo é grátis e ilimitada para todos, com ou sem assinatura."),
    ("Quanto tempo leva cada história?", "Pouco. As histórias são curtas: a maioria se lê em voz alta em até 5 minutos. Cabem na hora de dormir de um dia corrido, numa pausa do trabalho ou numa viagem."),
    ('A chamada de voz e vídeo é paga?', 'Não. É grátis e ilimitada para todos, em qualquer plano, inclusive no gratuito. Só o adulto liga a chamada e o vídeo, e nada é gravado.'),
    ("O que são as histórias em movimento?", "São histórias em que as ilustrações se movem suavemente no aparelho da criança, em vez de ficarem paradas. O movimento é sempre mudo: a única voz da leitura continua sendo a sua, ao vivo. Ele faz parte do plano Estrela Cadente, e as 3 histórias gratuitas já vêm com movimento."),
    ("Em quais idiomas?", "As histórias podem ser lidas em 8 idiomas: português do Brasil, português de Portugal, inglês, espanhol, italiano, alemão, francês e holandês. Os menus do app também estão nesses 8 idiomas."),
    ("Serve para avós, pais separados ou quem viaja a trabalho?", "Sim. O SameSTORY foi feito exatamente para essas situações: qualquer adulto que ame uma criança e esteja longe dela na hora de dormir."),
  ],
  avisar_h2="O app está chegando.", avisar_p="Deixe seu e-mail e avisamos assim que ele entrar no ar. Sem lista de spam, sem propaganda.",
  avisar_btn="Quero ser avisado", avisar_ou="Ou escreva direto para",
  # A faixa do fim da página depois do lançamento (D-SITE-8), no lugar do "Avise-me":
  baixar_h2='Leiam juntos hoje à noite.',
  baixar_p='O SameSTORY é grátis para baixar. Três histórias e a chamada de voz e vídeo não custam nada.',
  baixar_ou='Dúvidas? Escreva para',
  mail_assunto="Quero ser avisado do lançamento", mail_corpo="Oi! Me avisem quando o SameSTORY estiver no ar.",
  rod_frase="Ler juntos, mesmo distantes. Um projeto independente, feito por um pai.",
  rod_app="O app", rod_legal="Legal", rod_idiomas="Idiomas",
  l_voz='Voz e vídeo grátis',
  l_como="Como funciona", l_mov="Histórias em movimento", l_est="Histórias", l_faq="Perguntas frequentes",
  l_sobre="Sobre nós", l_contato="Contato", l_priv="Privacidade", l_termos="Termos de uso",
  l_excluir="Excluir conta", l_criancas="Crianças e dados",
  creditos="SameSTORY · Na Mesma Estória. Marca com pedido de registro no INPI.",
  social="SameSTORY no",
),
# ------------------------------------------------- PORTUGUÊS DE PORTUGAL (D-SITE-9)
# Mesmo conteúdo do "pt", com o vocabulário que o app usa em Portugal
# (app_pt_PT.arb): ecrã, telemóvel, partilhar, "a app", subscrição, câmara,
# tratamento por "o seu"/"si". Nomes dos personagens = title_pt_PT do catálogo.
"pt_PT": dict(
  html_lang="pt-PT", og_locale="pt_PT",
  title='Histórias infantis para ler em conjunto, perto ou à distância | SameSTORY',
  description='Lê em voz alta e o seu filho acompanha as ilustrações: lado a lado no mesmo aparelho ou cada um no seu, na mesma página, ao mesmo tempo, a qualquer distância. Voz e vídeo grátis e ilimitados.',
  og_title="SameSTORY — Ler juntos, mesmo à distância",
  og_desc='Lê em voz alta e o seu filho acompanha as ilustrações: juntinhos no mesmo aparelho ou cada um no seu, na mesma página, a qualquer distância. Voz e vídeo grátis e ilimitados.',
  og_alt="Um pai lê no telemóvel dele e o filho, na cama, acompanha a mesma história no seu",
  org_desc='Aplicação de leitura partilhada entre um adulto e uma criança, lado a lado ou em aparelhos diferentes, em tempo real.',
  app_desc='O adulto lê a história em voz alta e a criança acompanha as ilustrações: lado a lado no mesmo aparelho, ou sincronizadas no aparelho dela, em tempo real, a qualquer distância.',
  offer_desc="Três histórias são gratuitas, e a chamada de voz e vídeo é grátis e ilimitada. O plano de subscrição Estrela Cadente desbloqueia o catálogo completo, com as ilustrações em movimento.",
  idiomas_rotulo="Idioma",
  h1='Leia histórias com o seu filho, lado a lado ou mesmo estando longe.',
  chamada='Lê em voz alta e ele acompanha as ilustrações. Juntinhos, num aparelho só — ou cada um no seu, na mesma página, no mesmo instante, a qualquer distância.',
  btn_avisar="Avise-me quando for lançada", btn_como="Ver como funciona",
  # Botões das lojas (D-SITE-8): o texto oficial dos selos. Só aparecem com APP_PUBLICADO = True.
  btn_play='Disponível no Google Play', btn_app_store='Descarregar na App Store',
  nota="Android · 3 histórias grátis · histórias curtas · voz e vídeo grátis e ilimitados · a criança não cria conta",
  heroi_alt="Um pai lê uma história no telemóvel e o filho acompanha as ilustrações no telemóvel dele",
  vid_sob='Veja como é', vid_h2='A hora da história, mesmo à distância — em {seg} segundos.',
  vid_play='Ver o vídeo', vid_nota='Ao tocar, o vídeo abre no YouTube.',
  vid_outro_idioma='Por agora, o vídeo está em português do Brasil.',   # aparece só quando o vídeo não é do idioma da página
  como_sob="Como funciona", como_h2='Duas formas de ler juntos.',
  formas=[
    ('📱 Um aparelho', 'Lado a lado', 'No mesmo telemóvel ou tablet, bem pertinho: a ilustração ocupa o ecrã e o texto aparece em baixo, como uma legenda, para ler em voz alta. Não é preciso ligar nada — é abrir e ler.', 'Pai e filho abraçados, a ler no mesmo telemóvel'),
    ('📱📱 Dois aparelhos', 'À distância', 'Um código de 6 caracteres ou um QR liga o telemóvel ou tablet da criança à sua conta, uma única vez. Cada página que vira aparece logo do outro lado, com a sua voz ao vivo, e o seu rosto se quiser, pela chamada grátis da app — ou pelo telefone.', 'Pai e filho, cada um com um telemóvel, ligados'),
  ],
  como_nota='Começaram lado a lado e a criança pegou no tablet dela? A leitura passa sozinha para os dois aparelhos, na mesma página.',
  # Voz e vídeo grátis e ilimitados (D-SITE-7)
  voz_sob='Chamada de voz e vídeo', voz_h2='Leia a olhar nos olhos dele. De graça e sem limite.',
  voz_p='Durante a leitura, liga a chamada de voz com um toque, e o vídeo com outro: ele ouve a sua voz e vê o seu rosto num cantinho do ecrã, enquanto as ilustrações seguem a página que vira.',
  voz_itens=[
    ('Grátis e ilimitada', 'Voz e vídeo sem limite de minutos, em qualquer plano, incluindo o gratuito. Ligue sempre que quiser, enquanto usam a app.'),
    ('Só o adulto liga e desliga', 'A criança não tem botão de câmara e vê-se sempre num cantinho do ecrã quando a câmara está ligada.'),
    ('Ninguém grava, nem nós', 'A voz e a imagem vão diretamente de um aparelho para o outro, encriptadas. Nada fica guardado depois.'),
  ],
  mov_sob="✨ Em movimento", mov_h2="As ilustrações ganham vida — e a voz continua a ser a sua.",
  mov_p="Nas histórias marcadas com ✨, a ilustração não fica parada à espera. Ela respira: a câmara aproxima-se devagar, a cena abre-se. A criança acompanha do outro lado como se fosse um pequeno filme — só que quem conta é o adulto, ao vivo.",
  mov_lista=["O movimento é <strong>sempre mudo</strong>. Nenhuma narração artificial entra na sua leitura.",
             "Continua a ser o adulto a comandar: a cena só avança quando vira a página.",
             "Se a internet estiver fraca, a história passa sozinha para a versão parada e a leitura não encrava."],
  mov_nota="O movimento faz parte do plano Estrela Cadente. As 3 histórias gratuitas já o incluem.",
  cap_classico="Clássico", cap_mov="Em movimento", selo_mov="✨ Em movimento", selo_gratis="Grátis",
  mov_alt="Capa do Bebé Luca 01, parada e em movimento",
  quem_sob="Para quem é", quem_h2='Feito para quem ama uma criança — pertinho ou longe na hora de dormir.',
  quem=[('Na hora de dormir, juntinhos', 'No mesmo telemóvel, abraçados na cama: a ilustração enche o ecrã e o texto fica em baixo, para ler sem largar o abraço.'),
        ('Na mesma casa, em quartos diferentes', 'O adulto no sofá, a criança já deitada na cama dela: cada um no seu aparelho, a mesma história, a sua voz a chegar pela chamada da app.'),
        ("Quem viaja em trabalho", "Está noutra cidade, num quarto de hotel, e chegou a hora de dormir. A leitura da noite acontece na mesma."),
        ("Avós que vivem longe", "A avó lê, o neto vê as ilustrações e o rosto dela num cantinho do ecrã. Sem ter de segurar o telefone apontado para o livro."),
        ("Pais e mães separados", "Nas noites em que a criança está na outra casa, a leitura continua a ser um ritual seu — não uma ausência."),
        ("Família noutro país", "As histórias podem ser lidas em 8 idiomas. O adulto escolhe o idioma da leitura, e a criança acompanha as mesmas ilustrações.")],
  est_sob="Histórias", est_h2="Personagens originais, escritas e ilustradas para esta app.",
  est_p="Nada de conteúdo genérico: cada personagem nasceu aqui. Histórias curtas: a maioria lê-se em 5 minutos ou menos. Toque numa capa para ver a história.",
  parte_de="Parte {p} de {t}", fila_rotulo="Histórias de",
  personagens={
    "bebe_luca": ("Bebé Luca, o Zombie Bonzinho", "Um zombiezinho não tão doce que só quer fazer o bem, às vezes."),
    "veloz": ("Veloz, a Tartaruga Despachada", "A tartaruga que descobriu a sua própria velocidade."),
    "fernando_o_lobisomem_vegano": ("Fernando, o Lobisomem Vegano", "Um lobisomem apaixonado por beterrabas e pelo ambiente."),
    "dudu": ("Dudu, o Menino do Contra", "O menino que diz não a tudo… até descobrir o sim."),
    "homem_catenga": ("O Homem Lagartixa", "O herói do sertão de Alagoas, no Brasil."),
  },
  faq_sob="Perguntas frequentes", faq_h2="O que as pessoas perguntam antes de descarregar.",
  faq=[
    ("Como funciona o SameSTORY à distância?", "Abre a história no seu telemóvel e vira as páginas normalmente enquanto lê em voz alta. O telemóvel da criança acompanha e mostra a ilustração da mesma página, no mesmo instante, mesmo que estejam em cidades diferentes."),
    ('Dá para ler juntos, no mesmo aparelho?', 'Sim. Lado a lado, basta um telemóvel ou tablet: a ilustração ocupa o ecrã e o texto aparece em baixo, como uma legenda, para o adulto ler em voz alta. Se a criança quiser acompanhar no aparelho dela, basta ligá-lo, e a leitura passa sozinha para os dois.'),
    ("A voz é gravada ou é uma narração automática?", "Nem uma coisa nem outra. A voz é a sua, ao vivo. O SameSTORY não usa narração artificial e nunca grava o áudio nem o vídeo da chamada."),
    ("A criança precisa de criar uma conta?", "Não. Só o adulto responsável tem conta. O aparelho da criança é ligado por um código e não pede nome, e-mail, palavra-passe nem qualquer dado pessoal."),
    ("É gratuito?", "Três histórias são gratuitas, completas, sem prazo e também em movimento. O catálogo completo, com as ilustrações em movimento, está no plano de subscrição Estrela Cadente, que o adulto pode cancelar quando quiser no Google Play. A chamada de voz e vídeo é grátis e ilimitada para todos, com ou sem subscrição."),
    ("Quanto tempo demora cada história?", "Pouco. As histórias são curtas: a maioria lê-se em voz alta em 5 minutos ou menos. Cabem na hora de dormir de um dia corrido, numa pausa do trabalho ou numa viagem."),
    ('A chamada de voz e vídeo é paga?', 'Não. É grátis e ilimitada para todos, em qualquer plano, incluindo o gratuito. Só o adulto liga a chamada e o vídeo, e nada é gravado.'),
    ("O que são as histórias em movimento?", "São histórias em que as ilustrações se movem suavemente no aparelho da criança, em vez de ficarem paradas. O movimento é sempre mudo: a única voz da leitura continua a ser a sua, ao vivo. Faz parte do plano Estrela Cadente, e as 3 histórias gratuitas já incluem movimento."),
    ("Em que idiomas?", "As histórias podem ser lidas em 8 idiomas: português de Portugal, português do Brasil, inglês, espanhol, italiano, alemão, francês e neerlandês. Os menus da app também estão nestes 8 idiomas."),
    ("Serve para avós, pais separados ou quem viaja em trabalho?", "Sim. O SameSTORY foi feito exatamente para estas situações: qualquer adulto que ame uma criança e esteja longe dela na hora de dormir."),
  ],
  avisar_h2="A app está a chegar.", avisar_p="Deixe o seu e-mail e avisamos assim que estiver disponível. Sem listas de spam, sem publicidade.",
  avisar_btn="Quero ser avisado", avisar_ou="Ou escreva diretamente para",
  # A faixa do fim da página depois do lançamento (D-SITE-8), no lugar do "Avise-me":
  baixar_h2='Leiam juntos esta noite.',
  baixar_p='O SameSTORY é grátis para descarregar. Três histórias e a chamada de voz e vídeo não custam nada.',
  baixar_ou='Dúvidas? Escreva para',
  mail_assunto="Quero ser avisado do lançamento", mail_corpo="Olá! Avisem-me quando o SameSTORY estiver disponível.",
  rod_frase="Ler juntos, mesmo à distância. Um projeto independente, feito por um pai.",
  rod_app="A app", rod_legal="Legal", rod_idiomas="Idiomas",
  l_voz='Voz e vídeo grátis',
  l_como="Como funciona", l_mov="Histórias em movimento", l_est="Histórias", l_faq="Perguntas frequentes",
  l_sobre="Sobre nós", l_contato="Contacto", l_priv="Privacidade", l_termos="Termos de utilização",
  l_excluir="Eliminar conta", l_criancas="Crianças e dados",
  creditos="SameSTORY · Na Mesma Estória. Marca com pedido de registo no INPI do Brasil.",
  social="SameSTORY no",
),
# ------------------------------------------------------------------- ENGLISH
"en": dict(
  html_lang="en", og_locale="en_US",
  title='Bedtime stories to read together, near or far | SameSTORY',
  description='Read aloud while your child follows the illustrations: side by side on one device, or each on their own, on the same page at the same moment, from any distance. Free, unlimited voice and video calls.',
  og_title="SameSTORY — Reading together, even apart",
  og_desc='You read aloud and your child follows the illustrations: snuggled up on one device, or each on their own, on the same page, from any distance. Free, unlimited voice and video calls.',
  og_alt="A father reads on his phone while his son, in bed, follows the same story on his",
  org_desc='A shared-reading app for an adult and a child, side by side or on different devices, in real time.',
  app_desc='The adult reads the story aloud and the child follows the illustrations: side by side on the same device, or synchronized on their own device, in real time, from any distance.',
  offer_desc="Three stories are free, and voice and video calls are free and unlimited. The Shooting Star subscription plan unlocks the full catalog, with the illustrations in motion.",
  idiomas_rotulo="Language",
  h1="Read stories with your child, side by side or even when you're far away.",
  chamada='You read aloud and your child follows the illustrations. Snuggled up on one device — or each on their own, on the same page, at the same moment, from any distance.',
  btn_avisar="Notify me at launch", btn_como="See how it works",
  # Botões das lojas (D-SITE-8): o texto oficial dos selos. Só aparecem com APP_PUBLICADO = True.
  btn_play='Get it on Google Play', btn_app_store='Download on the App Store',
  nota="Android · 3 free stories · short stories · free, unlimited voice and video · the child doesn't need an account",
  heroi_alt="A father reads a story on his phone and his son follows the illustrations on his",
  vid_sob='Watch it', vid_h2='Story time, even from afar — in {seg} seconds.',
  vid_play='Watch the video', vid_nota='Tapping plays the video from YouTube.',
  vid_outro_idioma='For now, the video is in Portuguese.',   # aparece só quando o vídeo não é do idioma da página
  como_sob="How it works", como_h2='Two ways to read together.',
  formas=[
    ('📱 One device', 'Side by side', 'On the same phone or tablet, snuggled up: the illustration fills the screen and the text appears below, like a subtitle, for you to read aloud. Nothing to link — just open and read.', 'Father and son cuddled up, reading on the same phone'),
    ('📱📱 Two devices', 'From afar', "A 6-character code or a QR code links the child's phone or tablet to your account, once. Every page you turn shows up instantly on the other side, with your voice live, and your face if you like, through the app's free call — or over the phone.", 'Father and son, each with a phone, connected'),
  ],
  como_nota='Started side by side and your child grabbed their own tablet? Reading moves to both devices on its own, on the same page.',
  # Voz e vídeo grátis e ilimitados (D-SITE-7)
  voz_sob='Voice and video call', voz_h2='Read looking into their eyes. Free and unlimited.',
  voz_p='While you read, one tap starts the voice call and another turns on video: your child hears your voice and sees your face in a corner of the screen, while the illustrations follow the page you turn.',
  voz_itens=[
    ('Free and unlimited', 'Voice and video with no minute limit, on any plan, including the free one. Call whenever you like while you use the app.'),
    ('Only you turn it on and off', 'The child has no camera button and always sees themselves in a corner of the screen while the camera is on.'),
    ('Nobody records it, not even us', 'Voice and image go straight from one device to the other, encrypted. Nothing is kept afterwards.'),
  ],
  mov_sob="✨ In motion", mov_h2="The illustrations come to life — and the voice is still yours.",
  mov_p="In stories marked with ✨, the illustration doesn't just sit there. It breathes: the camera slowly moves in, the scene opens up. Your child watches it like a little film — except you are the one telling it, live.",
  mov_lista=["The motion is <strong>always silent</strong>. No artificial narration ever enters your reading.",
             "You stay in charge: the scene only moves on when you turn the page.",
             "If the connection is poor, the story switches to the still version on its own and reading never freezes."],
  mov_nota="Motion is part of the Shooting Star plan. The 3 free stories already include it.",
  cap_classico="Classic", cap_mov="In motion", selo_mov="✨ In motion", selo_gratis="Free",
  mov_alt="Cover of Baby Luca 01, still and in motion",
  quem_sob="Who it's for", quem_h2='Made for anyone who loves a child — close by or far away at bedtime.',
  quem=[('Snuggled up at bedtime', 'On the same phone, cuddled up in bed: the illustration fills the screen and the text sits below, so you can read without letting go of the hug.'),
        ('Same house, different rooms', "You on the sofa, your child already in bed: each on their own device, the same story, your voice coming through the app's call."),
        ("Parents who travel for work", "You're in another city, in a hotel room, and bedtime has come. The bedtime story happens just the same."),
        ("Grandparents who live far away", "Grandma reads, her grandchild sees the pictures and her face in a corner of the screen. No holding the phone up to a book."),
        ("Separated parents", "On the nights your child is at the other home, reading together is still your ritual — not an absence."),
        ("Family in another country", "Stories can be read in 8 languages. The adult picks the reading language, and the child follows the same illustrations.")],
  est_sob="Stories", est_h2="Original characters, written and illustrated for this app.",
  est_p="No generic content: every character was born here. Short stories: most take 5 minutes or less to read. Tap a cover to see the story.",
  parte_de="Part {p} of {t}", fila_rotulo="Stories with",
  personagens={
    "bebe_luca": ("Baby Luca, the Good Zombie", "A not-so-sweet little zombie who just wants to do good — sometimes."),
    "veloz": ("Speedy, the Swift Tortoise", "The tortoise who discovered her own kind of speed."),
    "fernando_o_lobisomem_vegano": ("Fernando, the Vegan Werewolf", "A werewolf who loves beetroot and the environment."),
    "dudu": ("Eddie, the Contrary Kid", "The kid who says no to everything… until he finds his yes."),
    "homem_catenga": ("Gecko Man", "The hero of the backlands of Alagoas, in Brazil."),
  },
  faq_sob="Frequently asked questions", faq_h2="What people ask before downloading.",
  faq=[
    ("How does SameSTORY work from a distance?", "You open the story on your phone and turn the pages as usual while reading aloud. The child's phone follows along and shows the illustration of the same page, at the same moment, even if you are in different cities."),
    ('Can we read together on the same device?', 'Yes. Side by side, one phone or tablet is enough: the illustration fills the screen and the text appears below, like a subtitle, for the adult to read aloud. If the child wants to follow on their own device, just link it and the reading moves to both on its own.'),
    ("Is the voice recorded, or is it automatic narration?", "Neither. The voice is yours, live. SameSTORY does not use artificial narration and never records the audio or video of the call."),
    ("Does the child need an account?", "No. Only the responsible adult has an account. The child's device is linked with a code and never asks for a name, email, password or any personal data."),
    ("Is it free?", "Three stories are free, complete, with no time limit, in motion too. The full catalog, with the illustrations in motion, is available with the Shooting Star subscription plan, which the adult can cancel anytime on Google Play. Voice and video calls are free and unlimited for everyone, with or without a subscription."),
    ("How long does each story take?", "Not long. The stories are short: most take 5 minutes or less to read aloud. They fit into bedtime on a busy day, a break at work or a trip."),
    ('Do voice and video calls cost extra?', 'No. They are free and unlimited for everyone, on any plan, including the free one. Only the adult starts the call and turns on video, and nothing is recorded.'),
    ("What are the stories in motion?", "They are stories in which the illustrations move gently on the child's device instead of standing still. The motion is always silent: the only voice in the reading is still yours, live. It is part of the Shooting Star plan, and the 3 free stories already come with motion."),
    ("In which languages?", "Stories can be read in 8 languages: Brazilian Portuguese, European Portuguese, English, Spanish, Italian, German, French and Dutch. The app's menus are also available in these 8 languages."),
    ("Is it for grandparents, separated parents or people who travel for work?", "Yes. SameSTORY was made for exactly these situations: any adult who loves a child and is far away from them at bedtime."),
  ],
  avisar_h2="The app is coming soon.", avisar_p="Leave your email and we'll let you know as soon as it's live. No spam lists, no advertising.",
  avisar_btn="Notify me", avisar_ou="Or write directly to",
  # A faixa do fim da página depois do lançamento (D-SITE-8), no lugar do "Avise-me":
  baixar_h2='Read together tonight.',
  baixar_p='SameSTORY is free to download. Three stories and voice and video calls cost nothing.',
  baixar_ou='Questions? Write to',
  mail_assunto="Notify me at launch", mail_corpo="Hi! Please let me know when SameSTORY is live.",
  rod_frase="Reading together, even apart. An independent project, made by a dad.",
  rod_app="The app", rod_legal="Legal", rod_idiomas="Languages",
  l_voz='Free voice and video',
  l_como="How it works", l_mov="Stories in motion", l_est="Stories", l_faq="FAQ",
  l_sobre="About us", l_contato="Contact", l_priv="Privacy", l_termos="Terms of use",
  l_excluir="Delete account", l_criancas="Children and data",
  creditos="SameSTORY · Na Mesma Estória. Trademark application filed with Brazil's INPI.",
  social="SameSTORY on",
),
# ------------------------------------------------------------------- ESPAÑOL
"es": dict(
  html_lang="es", og_locale="es_ES",
  title='Cuentos infantiles para leer juntos, cerca o a distancia | SameSTORY',
  description='Lee en voz alta y tu hijo sigue las ilustraciones: juntos en un solo dispositivo o cada uno en el suyo, en la misma página, al mismo tiempo, a cualquier distancia. Voz y video gratis e ilimitados.',
  og_title="SameSTORY — Leer juntos, aunque estén lejos",
  og_desc='Tú lees en voz alta y tu hijo sigue las ilustraciones: juntitos en un solo dispositivo o cada uno en el suyo, en la misma página, a cualquier distancia. Voz y video gratis e ilimitados.',
  og_alt="Un padre lee en su móvil y su hijo, en la cama, sigue el mismo cuento en el suyo",
  org_desc='Aplicación de lectura compartida entre un adulto y un niño, juntos o en dispositivos diferentes, en tiempo real.',
  app_desc='El adulto lee el cuento en voz alta y el niño sigue las ilustraciones: juntos en el mismo dispositivo o sincronizadas en el suyo, en tiempo real, a cualquier distancia.',
  offer_desc="Tres cuentos son gratuitos, y la llamada de voz y video es gratis e ilimitada. El plan de suscripción Estrella Fugaz desbloquea el catálogo completo, con las ilustraciones en movimiento.",
  idiomas_rotulo="Idioma",
  h1='Lee cuentos con tu hijo, a su lado o aunque estés lejos.',
  chamada='Tú lees en voz alta y él sigue las ilustraciones. Juntitos, en un solo dispositivo — o cada uno en el suyo, en la misma página, en el mismo instante, a cualquier distancia.',
  btn_avisar="Avísame cuando se lance", btn_como="Ver cómo funciona",
  # Botões das lojas (D-SITE-8): o texto oficial dos selos. Só aparecem com APP_PUBLICADO = True.
  btn_play='Disponible en Google Play', btn_app_store='Descárgalo en el App Store',
  nota="Android · 3 cuentos gratis · cuentos cortos · voz y video gratis e ilimitados · el niño no crea cuenta",
  heroi_alt="Un padre lee un cuento en su móvil y su hijo sigue las ilustraciones en el suyo",
  vid_sob='Míralo', vid_h2='La hora del cuento, aunque estén lejos — en {seg} segundos.',
  vid_play='Ver el vídeo', vid_nota='Al tocar, el vídeo se abre desde YouTube.',
  vid_outro_idioma='Por ahora, el vídeo está en portugués.',   # aparece só quando o vídeo não é do idioma da página
  como_sob="Cómo funciona", como_h2='Dos formas de leer juntos.',
  formas=[
    ('📱 Un dispositivo', 'Juntos', 'En el mismo móvil o tableta, bien cerquita: la ilustración ocupa la pantalla y el texto aparece abajo, como un subtítulo, para que lo leas en voz alta. No hay que vincular nada: abrir y leer.', 'Padre e hijo abrazados, leyendo en el mismo móvil'),
    ('📱📱 Dos dispositivos', 'A distancia', 'Un código de 6 caracteres o un QR conecta el móvil o la tableta del niño a tu cuenta, una sola vez. Cada página que pasas aparece al instante del otro lado, con tu voz en vivo, y tu cara si quieres, por la llamada gratis de la app — o por teléfono.', 'Padre e hijo, cada uno con un móvil, conectados'),
  ],
  como_nota='¿Empezáis juntos y luego el niño quiere su propia tableta? La lectura pasa sola a los dos dispositivos, en la misma página.',
  # Voz e vídeo grátis e ilimitados (D-SITE-7)
  voz_sob='Llamada de voz y video', voz_h2='Lee mirándole a los ojos. Gratis y sin límite.',
  voz_p='Durante la lectura, activas la llamada de voz con un toque y el video con otro: el niño oye tu voz y ve tu cara en un rincón de la pantalla, mientras las ilustraciones siguen la página que pasas.',
  voz_itens=[
    ('Gratis e ilimitada', 'Voz y video sin límite de minutos, en cualquier plan, incluido el gratuito. Llama siempre que quieras mientras usáis la app.'),
    ('Solo tú la enciendes y la apagas', 'El niño no tiene botón de cámara y siempre se ve en un rincón de la pantalla cuando la cámara está encendida.'),
    ('Nadie graba, ni nosotros', 'La voz y la imagen van directo de un dispositivo al otro, cifradas. No queda nada guardado después.'),
  ],
  mov_sob="✨ En movimiento", mov_h2="Las ilustraciones cobran vida — y la voz sigue siendo la tuya.",
  mov_p="En los cuentos marcados con ✨, la ilustración no se queda quieta esperando. Respira: la cámara se acerca despacio, la escena se abre. El niño lo sigue del otro lado como una pequeña película — solo que quien la cuenta eres tú, en vivo.",
  mov_lista=["El movimiento es <strong>siempre mudo</strong>. Ninguna narración artificial entra en tu lectura.",
             "Tú sigues al mando: la escena solo avanza cuando pasas la página.",
             "Si la conexión es mala, el cuento pasa solo a la versión fija y la lectura no se traba."],
  mov_nota="El movimiento forma parte del plan Estrella Fugaz. Los 3 cuentos gratuitos ya lo incluyen.",
  cap_classico="Clásico", cap_mov="En movimiento", selo_mov="✨ En movimiento", selo_gratis="Gratis",
  mov_alt="Portada de Bebé Luca 01, fija y en movimiento",
  quem_sob="Para quién es", quem_h2='Hecho para quien quiere a un niño — cerca o lejos a la hora de dormir.',
  quem=[('Juntitos a la hora de dormir', 'En el mismo móvil, abrazados en la cama: la ilustración llena la pantalla y el texto queda abajo, para que leas sin soltar el abrazo.'),
        ('Misma casa, cuartos distintos', 'Tú en el sofá, él ya acostado en su cama: cada uno en su dispositivo, el mismo cuento, tu voz llegando por la llamada de la app.'),
        ("Quien viaja por trabajo", "Estás en otra ciudad, en un hotel, y llegó la hora de dormir. La lectura de la noche sucede igual."),
        ("Abuelos que viven lejos", "La abuela lee, el nieto ve las ilustraciones y su cara en un rincón de la pantalla. Sin sostener el teléfono frente al libro."),
        ("Padres y madres separados", "Las noches en que el niño está en la otra casa, la lectura sigue siendo un ritual tuyo — no una ausencia."),
        ("Familia en otro país", "Los cuentos se pueden leer en 8 idiomas. El adulto elige el idioma de la lectura, y el niño sigue las mismas ilustraciones.")],
  est_sob="Cuentos", est_h2="Personajes originales, escritos e ilustrados para esta app.",
  est_p="Nada de contenido genérico: cada personaje nació aquí. Cuentos cortos: la mayoría se lee en 5 minutos o menos. Toca una portada para ver el cuento.",
  parte_de="Parte {p} de {t}", fila_rotulo="Cuentos de",
  personagens={
    "bebe_luca": ("Bebé Luca, el Zombi Bueno", "Un pequeño zombi no tan dulce que solo quiere hacer el bien, a veces."),
    "veloz": ("Veloz, la tortuga ligera", "La tortuga que descubrió su propia velocidad."),
    "fernando_o_lobisomem_vegano": ("Fernando, el hombre lobo vegano", "Un hombre lobo apasionado por la remolacha y el medioambiente."),
    "dudu": ("Dudú, el niño llevacontrarias", "El niño que dice no a todo… hasta que descubre el sí."),
    "homem_catenga": ("El Hombre Lagartija", "El héroe del sertón de Alagoas, en Brasil."),
  },
  faq_sob="Preguntas frecuentes", faq_h2="Lo que la gente pregunta antes de descargar.",
  faq=[
    ("¿Cómo funciona SameSTORY a distancia?", "Abres el cuento en tu móvil y pasas las páginas como siempre mientras lees en voz alta. El móvil del niño te acompaña y muestra la ilustración de la misma página, en el mismo instante, aunque estéis en ciudades diferentes."),
    ('¿Se puede leer juntos en el mismo dispositivo?', 'Sí. Juntos, basta un móvil o una tableta: la ilustración ocupa la pantalla y el texto aparece abajo, como un subtítulo, para que el adulto lo lea en voz alta. Si el niño quiere seguirlo en su propio dispositivo, solo hay que vincularlo y la lectura pasa sola a los dos.'),
    ("¿La voz se graba o es una narración automática?", "Ni una cosa ni la otra. La voz es la tuya, en vivo. SameSTORY no usa narración artificial y no graba el audio ni el video de la llamada en ningún momento."),
    ("¿El niño necesita crear una cuenta?", "No. Solo el adulto responsable tiene cuenta. El dispositivo del niño se vincula con un código y no pide nombre, correo, contraseña ni ningún dato personal."),
    ("¿Es gratis?", "Tres cuentos son gratuitos, completos, sin límite de tiempo y también en movimiento. El catálogo completo, con las ilustraciones en movimiento, está en el plan de suscripción Estrella Fugaz, que el adulto puede cancelar cuando quiera desde Google Play. La llamada de voz y video es gratis e ilimitada para todos, con o sin suscripción."),
    ("¿Cuánto dura cada cuento?", "Poco. Los cuentos son cortos: la mayoría se lee en voz alta en 5 minutos o menos. Caben en la hora de dormir de un día ajetreado, en una pausa del trabajo o en un viaje."),
    ('¿La llamada de voz y video se paga?', 'No. Es gratis e ilimitada para todos, en cualquier plan, incluido el gratuito. Solo el adulto inicia la llamada y activa el video, y nada se graba.'),
    ("¿Qué son los cuentos en movimiento?", "Son cuentos en los que las ilustraciones se mueven suavemente en el dispositivo del niño, en lugar de quedarse quietas. El movimiento es siempre mudo: la única voz de la lectura sigue siendo la tuya, en vivo. Forma parte del plan Estrella Fugaz, y los 3 cuentos gratuitos ya vienen con movimiento."),
    ("¿En qué idiomas?", "Los cuentos se pueden leer en 8 idiomas: portugués de Brasil, portugués de Portugal, inglés, español, italiano, alemán, francés y neerlandés. Los menús de la app también están en estos 8 idiomas."),
    ("¿Sirve para abuelos, padres separados o quien viaja por trabajo?", "Sí. SameSTORY se hizo exactamente para esas situaciones: cualquier adulto que quiera a un niño y esté lejos de él a la hora de dormir."),
  ],
  avisar_h2="La app está por llegar.", avisar_p="Déjanos tu correo y te avisamos en cuanto esté disponible. Sin listas de spam, sin publicidad.",
  avisar_btn="Quiero que me avisen", avisar_ou="O escribe directamente a",
  # A faixa do fim da página depois do lançamento (D-SITE-8), no lugar do "Avise-me":
  baixar_h2='Esta noche, a leer juntos.',
  baixar_p='SameSTORY se descarga gratis. Tres cuentos y la llamada de voz y video no cuestan nada.',
  baixar_ou='¿Dudas? Escribe a',
  mail_assunto="Avisadme del lanzamiento", mail_corpo="¡Hola! Avisadme cuando SameSTORY esté disponible.",
  rod_frase="Leer juntos, aunque estén lejos. Un proyecto independiente, hecho por un padre.",
  rod_app="La app", rod_legal="Legal", rod_idiomas="Idiomas",
  l_voz='Voz y video gratis',
  l_como="Cómo funciona", l_mov="Cuentos en movimiento", l_est="Cuentos", l_faq="Preguntas frecuentes",
  l_sobre="Quiénes somos", l_contato="Contacto", l_priv="Privacidad", l_termos="Términos de uso",
  l_excluir="Eliminar cuenta", l_criancas="Niños y datos",
  creditos="SameSTORY · Na Mesma Estória. Marca con solicitud de registro ante el INPI de Brasil.",
  social="SameSTORY en",
),
# ------------------------------------------------------------------- ITALIANO
"it": dict(
  html_lang="it", og_locale="it_IT",
  title='Storie per bambini da leggere insieme, vicini o a distanza | SameSTORY',
  description='Leggi ad alta voce e tuo figlio segue le illustrazioni: vicini su un solo dispositivo o ognuno sul suo, alla stessa pagina, nello stesso momento, a qualsiasi distanza. Voce e video gratis e illimitati.',
  og_title="SameSTORY — Leggere insieme, anche lontani",
  og_desc='Tu leggi ad alta voce e tuo figlio segue le illustrazioni: vicini vicini su un solo dispositivo o ognuno sul suo, alla stessa pagina, a qualsiasi distanza. Voce e video gratis e illimitati.',
  og_alt="Un papà legge sul suo telefono e il figlio, a letto, segue la stessa storia sul suo",
  org_desc='App di lettura condivisa tra un adulto e un bambino, vicini o su dispositivi diversi, in tempo reale.',
  app_desc="L'adulto legge la storia ad alta voce e il bambino segue le illustrazioni: vicini sullo stesso dispositivo o sincronizzate sul suo, in tempo reale, a qualsiasi distanza.",
  offer_desc="Tre storie sono gratuite, e la chiamata vocale e video è gratis e illimitata. Il piano di abbonamento Stella Cadente sblocca il catalogo completo, con le illustrazioni in movimento.",
  idiomas_rotulo="Lingua",
  h1='Leggi storie con tuo figlio, fianco a fianco o anche da lontano.',
  chamada='Tu leggi ad alta voce e lui segue le illustrazioni. Vicini vicini, su un solo dispositivo — oppure ognuno sul suo, alla stessa pagina, nello stesso istante, a qualsiasi distanza.',
  btn_avisar="Avvisami al lancio", btn_como="Scopri come funziona",
  # Botões das lojas (D-SITE-8): o texto oficial dos selos. Só aparecem com APP_PUBLICADO = True.
  btn_play='Disponibile su Google Play', btn_app_store='Scarica su App Store',
  nota="Android · 3 storie gratis · storie brevi · voce e video gratis e illimitati · il bambino non crea un account",
  heroi_alt="Un papà legge una storia sul telefono e il figlio segue le illustrazioni sul suo",
  vid_sob='Guardalo', vid_h2="L'ora della storia, anche da lontano — in {seg} secondi.",
  vid_play='Guarda il video', vid_nota='Toccando, il video si apre da YouTube.',
  vid_outro_idioma='Per ora il video è in portoghese.',   # aparece só quando o vídeo não é do idioma da página
  como_sob="Come funziona", como_h2='Due modi di leggere insieme.',
  formas=[
    ('📱 Un dispositivo', 'Vicini', "Sullo stesso telefono o tablet, stretti stretti: l'illustrazione riempie lo schermo e il testo compare sotto, come un sottotitolo, da leggere ad alta voce. Niente da collegare: si apre e si legge.", 'Papà e figlio abbracciati che leggono sullo stesso telefono'),
    ('📱📱 Due dispositivi', 'A distanza', "Un codice di 6 caratteri o un QR collega il telefono o il tablet del bambino al tuo account, una volta sola. Ogni pagina che giri appare subito dall'altra parte, con la tua voce dal vivo, e il tuo viso se vuoi, con la chiamata gratuita dell'app — o al telefono.", 'Papà e figlio, ognuno con un telefono, collegati'),
  ],
  como_nota='Avete iniziato vicini e poi il bambino ha preso il suo tablet? La lettura passa da sola su entrambi i dispositivi, alla stessa pagina.',
  # Voz e vídeo grátis e ilimitados (D-SITE-7)
  voz_sob='Chiamata vocale e video', voz_h2='Leggi guardandolo negli occhi. Gratis e senza limiti.',
  voz_p='Durante la lettura, con un tocco avvii la chiamata vocale e con un altro il video: il bambino sente la tua voce e vede il tuo viso in un angolo dello schermo, mentre le illustrazioni seguono la pagina che giri.',
  voz_itens=[
    ('Gratis e illimitata', "Voce e video senza limiti di minuti, con qualsiasi piano, compreso quello gratuito. Chiama quando vuoi mentre usate l'app."),
    ('Solo tu la accendi e la spegni', 'Il bambino non ha il pulsante della fotocamera e si vede sempre in un angolo dello schermo quando la fotocamera è accesa.'),
    ('Nessuno registra, nemmeno noi', "La voce e l'immagine vanno direttamente da un dispositivo all'altro, crittografate. Dopo non resta nulla."),
  ],
  mov_sob="✨ In motion", mov_h2="Le illustrazioni prendono vita — e la voce resta la tua.",
  mov_p="Nelle storie segnate con ✨, l'illustrazione non resta ferma ad aspettare. Respira: la telecamera si avvicina piano, la scena si apre. Il bambino la segue dall'altra parte come un piccolo film — solo che a raccontarla sei tu, dal vivo.",
  mov_lista=["Il movimento è <strong>sempre muto</strong>. Nessuna narrazione artificiale entra nella tua lettura.",
             "Sei sempre tu a guidare: la scena va avanti solo quando giri pagina.",
             "Se la connessione è debole, la storia passa da sola alla versione ferma e la lettura non si blocca."],
  mov_nota="Il movimento fa parte del piano Stella Cadente. Le 3 storie gratuite lo includono già.",
  cap_classico="Classico", cap_mov="In motion", selo_mov="✨ In motion", selo_gratis="Gratis",
  mov_alt="Copertina di Bebè Luca 01, ferma e in movimento",
  quem_sob="Per chi è", quem_h2="Fatto per chi vuole bene a un bambino — vicino o lontano all'ora della nanna.",
  quem=[("Vicini vicini all'ora della nanna", "Sullo stesso telefono, abbracciati nel letto: l'illustrazione riempie lo schermo e il testo sta sotto, così leggi senza sciogliere l'abbraccio."),
        ('Stessa casa, stanze diverse', "Tu sul divano, lui già a letto: ognuno sul suo dispositivo, la stessa storia, la tua voce che arriva con la chiamata dell'app."),
        ("Chi viaggia per lavoro", "Sei in un'altra città, in una camera d'albergo, ed è arrivata l'ora della nanna. La lettura della sera avviene lo stesso."),
        ("Nonni che vivono lontano", "La nonna legge, il nipote vede le illustrazioni e il suo viso in un angolo dello schermo. Senza tenere il telefono puntato sul libro."),
        ("Genitori separati", "Nelle sere in cui il bambino è nell'altra casa, la lettura resta un vostro rituale — non un'assenza."),
        ("Famiglia in un altro paese", "Le storie si possono leggere in 8 lingue. L'adulto sceglie la lingua della lettura e il bambino segue le stesse illustrazioni.")],
  est_sob="Storie", est_h2="Personaggi originali, scritti e illustrati per questa app.",
  est_p="Niente contenuti generici: ogni personaggio è nato qui. Storie brevi: la maggior parte si legge in 5 minuti o meno. Tocca una copertina per vedere la storia.",
  parte_de="Parte {p} di {t}", fila_rotulo="Storie di",
  personagens={
    "bebe_luca": ("Bebè Luca, lo Zombi Buono", "Un piccolo zombi non proprio dolce che vuole solo fare del bene, a volte."),
    "veloz": ("Veloce, la tartaruga svelta", "La tartaruga che ha scoperto la sua velocità."),
    "fernando_o_lobisomem_vegano": ("Fernando, il lupo mannaro vegano", "Un lupo mannaro appassionato di barbabietole e di natura."),
    "dudu": ("Dudù, il bastian contrario", "Il bambino che dice no a tutto… finché non scopre il sì."),
    "homem_catenga": ("L'Uomo Lucertola", "L'eroe dell'entroterra di Alagoas, in Brasile."),
  },
  faq_sob="Domande frequenti", faq_h2="Cosa chiedono le persone prima di scaricarla.",
  faq=[
    ("Come funziona SameSTORY a distanza?", "Apri la storia sul tuo telefono e giri le pagine come sempre mentre leggi ad alta voce. Il telefono del bambino ti segue e mostra l'illustrazione della stessa pagina, nello stesso istante, anche se siete in città diverse."),
    ('Si può leggere insieme sullo stesso dispositivo?', "Sì. Vicini, basta un telefono o un tablet: l'illustrazione riempie lo schermo e il testo compare sotto, come un sottotitolo, perché l'adulto lo legga ad alta voce. Se il bambino vuole seguire sul suo dispositivo, basta collegarlo e la lettura passa da sola su entrambi."),
    ("La voce viene registrata o è una narrazione automatica?", "Né l'una né l'altra. La voce è la tua, dal vivo. SameSTORY non usa narrazione artificiale e non registra mai l'audio né il video della chiamata."),
    ("Il bambino deve creare un account?", "No. Solo l'adulto responsabile ha un account. Il dispositivo del bambino viene collegato con un codice e non chiede nome, e-mail, password né alcun dato personale."),
    ("È gratis?", "Tre storie sono gratuite, complete, senza scadenza e anche in movimento. Il catalogo completo, con le illustrazioni in movimento, è nel piano di abbonamento Stella Cadente, che l'adulto può annullare quando vuole da Google Play. La chiamata vocale e video è gratis e illimitata per tutti, con o senza abbonamento."),
    ("Quanto dura ogni storia?", "Poco. Le storie sono brevi: la maggior parte si legge ad alta voce in 5 minuti o meno. Trovano posto la sera di una giornata piena, in una pausa dal lavoro o in viaggio."),
    ('La chiamata vocale e video si paga?', "No. È gratis e illimitata per tutti, con qualsiasi piano, compreso quello gratuito. Solo l'adulto avvia la chiamata e attiva il video, e niente viene registrato."),
    ("Cosa sono le storie in movimento?", "Sono storie in cui le illustrazioni si muovono dolcemente sul dispositivo del bambino, invece di restare ferme. Il movimento è sempre muto: l'unica voce della lettura resta la tua, dal vivo. Fa parte del piano Stella Cadente, e le 3 storie gratuite hanno già il movimento."),
    ("In quali lingue?", "Le storie si possono leggere in 8 lingue: portoghese del Brasile, portoghese europeo, inglese, spagnolo, italiano, tedesco, francese e olandese. Anche i menu dell'app sono in queste 8 lingue."),
    ("Va bene per nonni, genitori separati o chi viaggia per lavoro?", "Sì. SameSTORY è nata proprio per queste situazioni: qualsiasi adulto che voglia bene a un bambino e sia lontano da lui all'ora della nanna."),
  ],
  avisar_h2="L'app sta arrivando.", avisar_p="Lasciaci la tua e-mail e ti avvisiamo appena sarà disponibile. Niente spam, niente pubblicità.",
  avisar_btn="Voglio essere avvisato", avisar_ou="Oppure scrivi direttamente a",
  # A faixa do fim da página depois do lançamento (D-SITE-8), no lugar do "Avise-me":
  baixar_h2='Stasera, leggete insieme.',
  baixar_p='SameSTORY si scarica gratis. Tre storie e la chiamata vocale e video non costano nulla.',
  baixar_ou='Domande? Scrivi a',
  mail_assunto="Avvisatemi al lancio", mail_corpo="Ciao! Avvisatemi quando SameSTORY sarà disponibile.",
  rod_frase="Leggere insieme, anche lontani. Un progetto indipendente, fatto da un papà.",
  rod_app="L'app", rod_legal="Note legali", rod_idiomas="Lingue",
  l_voz='Voce e video gratis',
  l_como="Come funziona", l_mov="Storie in movimento", l_est="Storie", l_faq="Domande frequenti",
  l_sobre="Chi siamo", l_contato="Contatti", l_priv="Privacy", l_termos="Termini di utilizzo",
  l_excluir="Elimina account", l_criancas="Bambini e dati",
  creditos="SameSTORY · Na Mesma Estória. Marchio con domanda di registrazione presso l'INPI brasiliano.",
  social="SameSTORY su",
),
# -------------------------------------------------------------------- DEUTSCH
"de": dict(
  html_lang="de", og_locale="de_DE",
  title='Geschichten zum Vorlesen für Kinder, nebeneinander oder aus der Ferne | SameSTORY',
  description='Sie lesen vor, Ihr Kind verfolgt die Bilder: nebeneinander auf einem Gerät oder jeder auf seinem, auf derselben Seite, im selben Moment, aus jeder Entfernung. Sprach- und Videoanrufe kostenlos und unbegrenzt.',
  og_title="SameSTORY — Gemeinsam lesen, auch aus der Ferne",
  og_desc='Sie lesen vor, Ihr Kind verfolgt die Bilder: eng beieinander auf einem Gerät oder jeder auf seinem, auf derselben Seite, aus jeder Entfernung. Sprach- und Videoanrufe kostenlos und unbegrenzt.',
  og_alt="Ein Vater liest auf seinem Handy vor, während sein Sohn im Bett dieselbe Geschichte auf seinem verfolgt",
  org_desc='App zum gemeinsamen Lesen für einen Erwachsenen und ein Kind, nebeneinander oder auf verschiedenen Geräten, in Echtzeit.',
  app_desc='Der Erwachsene liest die Geschichte vor und das Kind verfolgt die Bilder: nebeneinander auf demselben Gerät oder synchronisiert auf seinem eigenen, in Echtzeit, aus jeder Entfernung.',
  offer_desc="Drei Geschichten sind kostenlos, und Sprach- und Videoanrufe sind kostenlos und unbegrenzt. Der Abo-Tarif Sternschnuppe schaltet den vollständigen Katalog frei, mit bewegten Bildern.",
  idiomas_rotulo="Sprache",
  h1='Lesen Sie Ihrem Kind vor – Seite an Seite oder auch aus der Ferne.',
  chamada='Sie lesen vor, Ihr Kind verfolgt die Bilder. Eng beieinander auf einem Gerät – oder jeder auf seinem, auf derselben Seite, im selben Augenblick, aus jeder Entfernung.',
  btn_avisar="Zum Start benachrichtigen", btn_como="So funktioniert's",
  # Botões das lojas (D-SITE-8): o texto oficial dos selos. Só aparecem com APP_PUBLICADO = True.
  btn_play='Jetzt bei Google Play', btn_app_store='Laden im App Store',
  nota="Android · 3 kostenlose Geschichten · kurze Geschichten · Sprache und Video kostenlos und unbegrenzt · das Kind braucht kein Konto",
  heroi_alt="Ein Vater liest eine Geschichte auf dem Handy vor und sein Sohn verfolgt die Bilder auf seinem",
  vid_sob='Ansehen', vid_h2='Vorlesezeit, auch aus der Ferne – in {seg} Sekunden.',
  vid_play='Video ansehen', vid_nota='Beim Antippen wird das Video über YouTube abgespielt.',
  vid_outro_idioma='Das Video ist vorerst auf Portugiesisch.',   # aparece só quando o vídeo não é do idioma da página
  como_sob="So funktioniert's", como_h2='Zwei Arten, gemeinsam zu lesen.',
  formas=[
    ('📱 Ein Gerät', 'Nebeneinander', 'Auf demselben Handy oder Tablet, eng aneinandergekuschelt: Das Bild füllt den Bildschirm, der Text erscheint darunter wie ein Untertitel zum Vorlesen. Nichts zu koppeln – öffnen und lesen.', 'Vater und Sohn kuscheln sich aneinander und lesen auf demselben Handy'),
    ('📱📱 Zwei Geräte', 'Aus der Ferne', 'Ein 6-stelliger Code oder ein QR-Code verbindet Handy oder Tablet des Kindes einmalig mit Ihrem Konto. Jede Seite, die Sie umblättern, erscheint sofort auf der anderen Seite – mit Ihrer Stimme, live, und auf Wunsch mit Ihrem Gesicht, über den kostenlosen Anruf der App oder am Telefon.', 'Vater und Sohn, jeder mit einem Handy, verbunden'),
  ],
  como_nota='Nebeneinander angefangen, und dann holt das Kind sein eigenes Tablet? Das Lesen wechselt von selbst auf beide Geräte, auf derselben Seite.',
  # Voz e vídeo grátis e ilimitados (D-SITE-7)
  voz_sob='Sprach- und Videoanruf', voz_h2='Vorlesen und sich dabei in die Augen sehen. Kostenlos und unbegrenzt.',
  voz_p='Beim Vorlesen starten Sie mit einem Tippen den Sprachanruf und mit einem zweiten das Video: Ihr Kind hört Ihre Stimme und sieht Ihr Gesicht in einer Ecke des Bildschirms, während die Bilder der Seite folgen, die Sie umblättern.',
  voz_itens=[
    ('Kostenlos und unbegrenzt', 'Sprache und Video ohne Minutenlimit, in jedem Tarif, auch im kostenlosen Zugang. Rufen Sie an, wann immer Sie möchten, während Sie die App nutzen.'),
    ('Nur Sie schalten ein und aus', 'Das Kind hat keinen Kamera-Knopf und sieht sich immer in einer Ecke des Bildschirms, solange die Kamera an ist.'),
    ('Niemand nimmt auf, auch wir nicht', 'Stimme und Bild gehen direkt von einem Gerät zum anderen, verschlüsselt. Danach bleibt nichts gespeichert.'),
  ],
  mov_sob="✨ In motion", mov_h2="Die Bilder werden lebendig – und die Stimme bleibt Ihre.",
  mov_p="In den mit ✨ markierten Geschichten steht das Bild nicht still. Es atmet: Die Kamera fährt langsam heran, die Szene öffnet sich. Das Kind schaut zu wie bei einem kleinen Film – nur erzählen Sie, live.",
  mov_lista=["Die Bewegung ist <strong>immer stumm</strong>. Keine künstliche Erzählstimme mischt sich in Ihr Vorlesen.",
             "Sie behalten die Führung: Die Szene geht erst weiter, wenn Sie umblättern.",
             "Bei schlechter Verbindung wechselt die Geschichte von selbst zur unbewegten Version, und das Lesen stockt nicht."],
  mov_nota="Die Bewegung gehört zum Tarif Sternschnuppe. Die 3 kostenlosen Geschichten haben sie bereits.",
  cap_classico="Klassisch", cap_mov="In motion", selo_mov="✨ In motion", selo_gratis="Kostenlos",
  mov_alt="Titelbild von Baby Luca 01, unbewegt und in Bewegung",
  quem_sob="Für wen", quem_h2='Für alle, die ein Kind lieben – ob nah oder fern zur Schlafenszeit.',
  quem=[('Eng gekuschelt vor dem Einschlafen', 'Auf demselben Handy, aneinandergekuschelt im Bett: Das Bild füllt den Bildschirm, der Text steht darunter – so lesen Sie vor, ohne die Umarmung zu lösen.'),
        ('Gleiches Zuhause, verschiedene Zimmer', 'Sie auf dem Sofa, Ihr Kind schon im Bett: jeder auf seinem Gerät, dieselbe Geschichte, Ihre Stimme über den Anruf in der App.'),
        ("Wer beruflich reist", "Sie sind in einer anderen Stadt, im Hotelzimmer, und es ist Schlafenszeit. Die Gutenachtgeschichte findet trotzdem statt."),
        ("Großeltern, die weit weg wohnen", "Oma liest, das Enkelkind sieht die Bilder und ihr Gesicht in einer Ecke des Bildschirms. Kein Handy, das man auf ein Buch halten muss."),
        ("Getrennte Eltern", "An den Abenden, an denen das Kind im anderen Zuhause ist, bleibt das Vorlesen Ihr Ritual – keine Abwesenheit."),
        ("Familie im Ausland", "Die Geschichten können in 8 Sprachen gelesen werden. Der Erwachsene wählt die Lesesprache, das Kind verfolgt dieselben Bilder.")],
  est_sob="Geschichten", est_h2="Eigene Figuren, für diese App geschrieben und illustriert.",
  est_p="Keine Massenware: Jede Figur ist hier entstanden. Kurze Geschichten: Die meisten sind in höchstens 5 Minuten vorgelesen. Tippen Sie auf ein Titelbild, um die Geschichte zu sehen.",
  parte_de="Teil {p} von {t}", fila_rotulo="Geschichten mit",
  personagens={
    "bebe_luca": ("Baby Luca, der gute Zombie", "Ein nicht ganz so süßer kleiner Zombie, der nur Gutes tun will – manchmal."),
    "veloz": ("Blitzi, die flinke Schildkröte", "Die Schildkröte, die ihr eigenes Tempo entdeckt hat."),
    "fernando_o_lobisomem_vegano": ("Fernando, der vegane Werwolf", "Ein Werwolf, der Rote Bete und die Natur liebt."),
    "dudu": ("Dudu, der Querkopf", "Der Junge, der zu allem Nein sagt … bis er sein Ja entdeckt."),
    "homem_catenga": ("Der Echsenmann", "Der Held aus dem Hinterland von Alagoas in Brasilien."),
  },
  faq_sob="Häufige Fragen", faq_h2="Was Eltern vor dem Herunterladen fragen.",
  faq=[
    ("Wie funktioniert SameSTORY aus der Ferne?", "Sie öffnen die Geschichte auf Ihrem Handy und blättern wie gewohnt um, während Sie vorlesen. Das Handy des Kindes folgt und zeigt das Bild derselben Seite im selben Moment – auch wenn Sie in verschiedenen Städten sind."),
    ('Kann man auch gemeinsam auf einem Gerät lesen?', 'Ja. Nebeneinander reicht ein Handy oder Tablet: Das Bild füllt den Bildschirm, der Text erscheint darunter wie ein Untertitel, damit der Erwachsene vorlesen kann. Möchte das Kind auf seinem eigenen Gerät mitlesen, koppeln Sie es einfach – das Lesen wechselt von selbst auf beide.'),
    ("Wird die Stimme aufgenommen oder ist es eine automatische Erzählung?", "Weder noch. Die Stimme ist Ihre, live. SameSTORY verwendet keine künstliche Erzählstimme und nimmt weder Ton noch Bild des Anrufs jemals auf."),
    ("Braucht das Kind ein Konto?", "Nein. Nur der verantwortliche Erwachsene hat ein Konto. Das Gerät des Kindes wird mit einem Code gekoppelt und fragt weder Namen, E-Mail, Passwort noch andere persönliche Daten ab."),
    ("Ist es kostenlos?", "Drei Geschichten sind kostenlos, vollständig, ohne Zeitlimit und auch in Bewegung. Der vollständige Katalog, mit bewegten Bildern, ist im Abo-Tarif Sternschnuppe enthalten, den der Erwachsene jederzeit über Google Play kündigen kann. Sprach- und Videoanrufe sind für alle kostenlos und unbegrenzt, mit oder ohne Abo."),
    ("Wie lange dauert eine Geschichte?", "Nicht lange. Die Geschichten sind kurz: Die meisten sind in höchstens 5 Minuten vorgelesen. Sie passen in die Gute-Nacht-Zeit nach einem vollen Tag, in eine Arbeitspause oder auf eine Reise."),
    ('Kosten Sprach- und Videoanrufe extra?', 'Nein. Sie sind für alle kostenlos und unbegrenzt, in jedem Tarif, auch im kostenlosen Zugang. Nur der Erwachsene startet den Anruf und schaltet das Video ein, und nichts wird aufgezeichnet.'),
    ("Was sind die Geschichten in Bewegung?", "Geschichten, deren Bilder sich auf dem Gerät des Kindes sanft bewegen, statt stillzustehen. Die Bewegung ist immer stumm: Die einzige Stimme beim Lesen bleibt Ihre, live. Sie gehört zum Tarif Sternschnuppe, und die 3 kostenlosen Geschichten haben sie bereits."),
    ("In welchen Sprachen?", "Die Geschichten können in 8 Sprachen gelesen werden: brasilianisches Portugiesisch, europäisches Portugiesisch, Englisch, Spanisch, Italienisch, Deutsch, Französisch und Niederländisch. Auch die Menüs der App gibt es in diesen 8 Sprachen."),
    ("Ist es etwas für Großeltern, getrennte Eltern oder Geschäftsreisende?", "Ja. SameSTORY wurde genau für diese Situationen gemacht: für jeden Erwachsenen, der ein Kind liebt und zur Schlafenszeit weit weg ist."),
  ],
  avisar_h2="Die App kommt bald.", avisar_p="Hinterlassen Sie Ihre E-Mail-Adresse, und wir melden uns, sobald sie verfügbar ist. Kein Spam, keine Werbung.",
  avisar_btn="Benachrichtigt mich", avisar_ou="Oder schreiben Sie direkt an",
  # A faixa do fim da página depois do lançamento (D-SITE-8), no lugar do "Avise-me":
  baixar_h2='Heute Abend gemeinsam lesen.',
  baixar_p='SameSTORY ist kostenlos herunterzuladen. Drei Geschichten sowie Sprach- und Videoanrufe kosten nichts.',
  baixar_ou='Fragen? Schreiben Sie an',
  mail_assunto="Benachrichtigung zum Start", mail_corpo="Hallo! Bitte sagt mir Bescheid, wenn SameSTORY verfügbar ist.",
  rod_frase="Gemeinsam lesen, auch aus der Ferne. Ein unabhängiges Projekt, gemacht von einem Vater.",
  rod_app="Die App", rod_legal="Rechtliches", rod_idiomas="Sprachen",
  l_voz='Sprache und Video kostenlos',
  l_como="So funktioniert's", l_mov="Geschichten in Bewegung", l_est="Geschichten", l_faq="Häufige Fragen",
  l_sobre="Über uns", l_contato="Kontakt", l_priv="Datenschutz", l_termos="Nutzungsbedingungen",
  l_excluir="Konto löschen", l_criancas="Kinder und Daten",
  creditos="SameSTORY · Na Mesma Estória. Marke beim brasilianischen INPI angemeldet.",
  social="SameSTORY auf",
),
# ------------------------------------------------------------------- FRANÇAIS
"fr": dict(
  html_lang="fr", og_locale="fr_FR",
  title='Histoires du soir à lire ensemble, côte à côte ou à distance | SameSTORY',
  description='Lisez à voix haute pendant que votre enfant suit les illustrations : côte à côte sur un seul appareil ou chacun sur le sien, à la même page, au même moment, à toute distance. Voix et vidéo gratuites et illimitées.',
  og_title="SameSTORY — Lire ensemble, même à distance",
  og_desc='Vous lisez à voix haute et votre enfant suit les illustrations : blottis sur un seul appareil ou chacun sur le sien, à la même page, à toute distance. Voix et vidéo gratuites et illimitées.',
  og_alt="Un papa lit sur son téléphone et son fils, au lit, suit la même histoire sur le sien",
  org_desc='Application de lecture partagée entre un adulte et un enfant, côte à côte ou sur des appareils différents, en temps réel.',
  app_desc="L'adulte lit l'histoire à voix haute et l'enfant suit les illustrations : côte à côte sur le même appareil, ou synchronisées sur le sien, en temps réel, à toute distance.",
  offer_desc="Trois histoires sont gratuites, et l'appel vocal et vidéo est gratuit et illimité. L'offre d'abonnement Étoile Filante débloque le catalogue complet, avec les illustrations en mouvement.",
  idiomas_rotulo="Langue",
  h1='Lisez des histoires avec votre enfant, côte à côte ou même à distance.',
  chamada="Vous lisez à voix haute et il suit les illustrations. Blottis l'un contre l'autre sur un seul appareil — ou chacun sur le sien, à la même page, au même instant, à n'importe quelle distance.",
  btn_avisar="Me prévenir au lancement", btn_como="Voir comment ça marche",
  # Botões das lojas (D-SITE-8): o texto oficial dos selos. Só aparecem com APP_PUBLICADO = True.
  btn_play='Disponible sur Google Play', btn_app_store="Télécharger dans l'App Store",
  nota="Android · 3 histoires gratuites · histoires courtes · voix et vidéo gratuites et illimitées · l'enfant ne crée pas de compte",
  heroi_alt="Un papa lit une histoire sur son téléphone et son fils suit les illustrations sur le sien",
  vid_sob='En vidéo', vid_h2="L'heure de l'histoire, même à distance — en {seg} secondes.",
  vid_play='Regarder la vidéo', vid_nota="En touchant, la vidéo s'ouvre depuis YouTube.",
  vid_outro_idioma="Pour l'instant, la vidéo est en portugais.",   # aparece só quando o vídeo não é do idioma da página
  como_sob="Comment ça marche", como_h2='Deux façons de lire ensemble.',
  formas=[
    ('📱 Un appareil', 'Côte à côte', "Sur le même téléphone ou la même tablette, blottis l'un contre l'autre : l'illustration remplit l'écran et le texte s'affiche en dessous, comme un sous-titre, pour que vous le lisiez à voix haute. Rien à relier : on ouvre et on lit.", 'Un papa et son fils blottis, en train de lire sur le même téléphone'),
    ('📱📱 Deux appareils', 'À distance', "Un code de 6 caractères ou un QR code relie le téléphone ou la tablette de l'enfant à votre compte, une seule fois. Chaque page que vous tournez apparaît aussitôt de l'autre côté, avec votre voix en direct, et votre visage si vous le souhaitez, grâce à l'appel gratuit de l'application — ou par téléphone.", 'Un papa et son fils, chacun avec un téléphone, reliés'),
  ],
  como_nota="Vous avez commencé côte à côte et l'enfant prend sa propre tablette ? La lecture passe toute seule sur les deux appareils, à la même page.",
  # Voz e vídeo grátis e ilimitados (D-SITE-7)
  voz_sob='Appel vocal et vidéo', voz_h2='Lisez en le regardant dans les yeux. Gratuit et illimité.',
  voz_p="Pendant la lecture, un toucher lance l'appel vocal, un autre active la vidéo : l'enfant entend votre voix et voit votre visage dans un coin de l'écran, pendant que les illustrations suivent la page que vous tournez.",
  voz_itens=[
    ('Gratuit et illimité', "Voix et vidéo sans limite de minutes, quelle que soit l'offre, y compris l'accès gratuit. Appelez quand vous voulez pendant que vous utilisez l'application."),
    ('Vous seul allumez et éteignez', "L'enfant n'a pas de bouton de caméra et se voit toujours dans un coin de l'écran quand la caméra est allumée."),
    ("Personne n'enregistre, pas même nous", "La voix et l'image vont directement d'un appareil à l'autre, chiffrées. Rien n'est conservé ensuite."),
  ],
  mov_sob="✨ In motion", mov_h2="Les illustrations prennent vie — et la voix reste la vôtre.",
  mov_p="Dans les histoires marquées ✨, l'illustration ne reste pas figée. Elle respire : la caméra s'approche doucement, la scène s'ouvre. L'enfant la suit de l'autre côté comme un petit film — sauf que c'est vous qui racontez, en direct.",
  mov_lista=["Le mouvement est <strong>toujours muet</strong>. Aucune narration artificielle ne s'invite dans votre lecture.",
             "Vous gardez la main : la scène n'avance que lorsque vous tournez la page.",
             "Si la connexion est faible, l'histoire passe toute seule à la version fixe et la lecture ne se bloque pas."],
  mov_nota="Le mouvement fait partie de l'offre Étoile Filante. Les 3 histoires gratuites l'incluent déjà.",
  cap_classico="Classique", cap_mov="In motion", selo_mov="✨ In motion", selo_gratis="Gratuit",
  mov_alt="Couverture de Bébé Luca 01, fixe et en mouvement",
  quem_sob="Pour qui", quem_h2="Pour tous ceux qui aiment un enfant — tout près ou loin à l'heure du coucher.",
  quem=[("Blottis à l'heure du coucher", "Sur le même téléphone, serrés dans le lit : l'illustration remplit l'écran et le texte est en dessous, pour lire sans lâcher le câlin."),
        ('Même maison, chambres différentes', "Vous sur le canapé, lui déjà au lit : chacun sur son appareil, la même histoire, votre voix qui arrive par l'appel de l'application."),
        ("Ceux qui voyagent pour le travail", "Vous êtes dans une autre ville, dans une chambre d'hôtel, et l'heure du coucher arrive. L'histoire du soir a lieu quand même."),
        ("Les grands-parents qui vivent loin", "Mamie lit, le petit-enfant voit les illustrations et son visage dans un coin de l'écran. Sans tenir le téléphone face au livre."),
        ("Les parents séparés", "Les soirs où l'enfant est dans l'autre maison, la lecture reste votre rituel — pas une absence."),
        ("La famille à l'étranger", "Les histoires peuvent être lues en 8 langues. L'adulte choisit la langue de lecture et l'enfant suit les mêmes illustrations.")],
  est_sob="Histoires", est_h2="Des personnages originaux, écrits et illustrés pour cette application.",
  est_p="Rien de générique : chaque personnage est né ici. Des histoires courtes : la plupart se lisent en 5 minutes ou moins. Touchez une couverture pour voir l'histoire.",
  parte_de="Partie {p} sur {t}", fila_rotulo="Histoires de",
  personagens={
    "bebe_luca": ("Bébé Luca, le Gentil Zombie", "Un petit zombie pas si doux qui veut seulement faire le bien, parfois."),
    "veloz": ("Rapida, la tortue rapide", "La tortue qui a découvert sa propre vitesse."),
    "fernando_o_lobisomem_vegano": ("Fernando, le loup-garou vegan", "Un loup-garou passionné de betteraves et de nature."),
    "dudu": ("Dudu, le petit contrariant", "Le petit garçon qui dit non à tout… jusqu'à découvrir le oui."),
    "homem_catenga": ("L'Homme Margouillat", "Le héros de l'arrière-pays d'Alagoas, au Brésil."),
  },
  faq_sob="Questions fréquentes", faq_h2="Ce que les parents demandent avant de télécharger.",
  faq=[
    ("Comment SameSTORY fonctionne-t-il à distance ?", "Vous ouvrez l'histoire sur votre téléphone et tournez les pages normalement en lisant à voix haute. Le téléphone de l'enfant suit et affiche l'illustration de la même page, au même instant, même si vous êtes dans des villes différentes."),
    ('Peut-on lire ensemble sur le même appareil ?', "Oui. Côte à côte, un seul téléphone ou une tablette suffit : l'illustration remplit l'écran et le texte s'affiche en dessous, comme un sous-titre, pour que l'adulte le lise à voix haute. Si l'enfant veut suivre sur son propre appareil, il suffit de le relier : la lecture passe toute seule sur les deux."),
    ("La voix est-elle enregistrée ou s'agit-il d'une narration automatique ?", "Ni l'un ni l'autre. La voix est la vôtre, en direct. SameSTORY n'utilise pas de narration artificielle et n'enregistre jamais l'audio ni la vidéo de l'appel."),
    ("L'enfant doit-il créer un compte ?", "Non. Seul l'adulte responsable a un compte. L'appareil de l'enfant est relié par un code et ne demande ni nom, ni e-mail, ni mot de passe, ni aucune donnée personnelle."),
    ("Est-ce gratuit ?", "Trois histoires sont gratuites, complètes, sans limite de durée et aussi en mouvement. Le catalogue complet, avec les illustrations en mouvement, est inclus dans l'offre d'abonnement Étoile Filante, que l'adulte peut résilier à tout moment sur Google Play. L'appel vocal et vidéo est gratuit et illimité pour tous, avec ou sans abonnement."),
    ("Combien de temps dure une histoire ?", "Peu de temps. Les histoires sont courtes : la plupart se lisent à voix haute en 5 minutes ou moins. Elles trouvent leur place au coucher après une journée chargée, pendant une pause au travail ou en voyage."),
    ("L'appel vocal et vidéo est-il payant ?", "Non. Il est gratuit et illimité pour tous, quelle que soit l'offre, y compris l'accès gratuit. Seul l'adulte lance l'appel et active la vidéo, et rien n'est enregistré."),
    ("Que sont les histoires en mouvement ?", "Ce sont des histoires dont les illustrations bougent doucement sur l'appareil de l'enfant, au lieu de rester figées. Le mouvement est toujours muet : la seule voix de la lecture reste la vôtre, en direct. Il fait partie de l'offre Étoile Filante, et les 3 histoires gratuites sont déjà en mouvement."),
    ("Dans quelles langues ?", "Les histoires peuvent être lues en 8 langues : portugais du Brésil, portugais européen, anglais, espagnol, italien, allemand, français et néerlandais. Les menus de l'application sont aussi disponibles dans ces 8 langues."),
    ("Est-ce adapté aux grands-parents, aux parents séparés ou à ceux qui voyagent pour le travail ?", "Oui. SameSTORY a été conçu précisément pour ces situations : tout adulte qui aime un enfant et qui est loin de lui à l'heure du coucher."),
  ],
  avisar_h2="L'application arrive bientôt.", avisar_p="Laissez votre e-mail et nous vous prévenons dès qu'elle sera disponible. Pas de spam, pas de publicité.",
  avisar_btn="Je veux être prévenu", avisar_ou="Ou écrivez directement à",
  # A faixa do fim da página depois do lançamento (D-SITE-8), no lugar do "Avise-me":
  baixar_h2='Ce soir, lisez ensemble.',
  baixar_p="SameSTORY se télécharge gratuitement. Trois histoires et l'appel vocal et vidéo ne coûtent rien.",
  baixar_ou='Des questions ? Écrivez à',
  mail_assunto="Prévenez-moi au lancement", mail_corpo="Bonjour ! Prévenez-moi quand SameSTORY sera disponible.",
  rod_frase="Lire ensemble, même à distance. Un projet indépendant, créé par un papa.",
  rod_app="L'application", rod_legal="Mentions légales", rod_idiomas="Langues",
  l_voz='Voix et vidéo gratuites',
  l_como="Comment ça marche", l_mov="Histoires en mouvement", l_est="Histoires", l_faq="Questions fréquentes",
  l_sobre="À propos", l_contato="Contact", l_priv="Confidentialité", l_termos="Conditions d'utilisation",
  l_excluir="Supprimer le compte", l_criancas="Enfants et données",
  creditos="SameSTORY · Na Mesma Estória. Marque en cours d'enregistrement auprès de l'INPI brésilien.",
  social="SameSTORY sur",
),
# ----------------------------------------------------------------- NEDERLANDS
"nl": dict(
  html_lang="nl", og_locale="nl_NL",
  title='Verhaaltjes voor het slapen gaan, naast elkaar of op afstand | SameSTORY',
  description='Lees hardop voor terwijl je kind de illustraties volgt: naast elkaar op één apparaat of ieder op het zijne, op dezelfde pagina, op hetzelfde moment, op elke afstand. Gratis en onbeperkt bellen met spraak en video.',
  og_title="SameSTORY — Samen lezen, ook op afstand",
  og_desc='Jij leest hardop voor en je kind volgt de illustraties: dicht tegen elkaar aan op één apparaat of ieder op het zijne, op dezelfde pagina, op elke afstand. Gratis en onbeperkt bellen met spraak en video.',
  og_alt="Een vader leest voor op zijn telefoon en zijn zoon volgt in bed hetzelfde verhaal op de zijne",
  org_desc='App voor samen lezen door een volwassene en een kind, naast elkaar of op verschillende apparaten, in realtime.',
  app_desc='De volwassene leest het verhaal hardop voor en het kind volgt de illustraties: naast elkaar op hetzelfde apparaat, of gesynchroniseerd op het zijne, in realtime, op elke afstand.',
  offer_desc="Drie verhalen zijn gratis, en bellen met spraak en video is gratis en onbeperkt. Het abonnement Vallende Ster ontgrendelt de volledige catalogus, met bewegende illustraties.",
  idiomas_rotulo="Taal",
  h1='Lees verhalen met je kind, naast elkaar of zelfs op afstand.',
  chamada='Jij leest hardop voor en je kind volgt de illustraties. Dicht tegen elkaar aan op één apparaat — of ieder op het zijne, op dezelfde pagina, op hetzelfde moment, op elke afstand.',
  btn_avisar="Laat het me weten bij de lancering", btn_como="Zo werkt het",
  # Botões das lojas (D-SITE-8): o texto oficial dos selos. Só aparecem com APP_PUBLICADO = True.
  btn_play='Ontdek het op Google Play', btn_app_store='Download in de App Store',
  nota="Android · 3 gratis verhalen · korte verhalen · spraak en video gratis en onbeperkt · het kind heeft geen account nodig",
  heroi_alt="Een vader leest een verhaal voor op zijn telefoon en zijn zoon volgt de illustraties op de zijne",
  vid_sob='Bekijk het', vid_h2='Voorleestijd, ook op afstand — in {seg} seconden.',
  vid_play='Bekijk de video', vid_nota='Als je tikt, wordt de video via YouTube afgespeeld.',
  vid_outro_idioma='De video is voorlopig in het Portugees.',   # aparece só quando o vídeo não é do idioma da página
  como_sob="Zo werkt het", como_h2='Twee manieren om samen te lezen.',
  formas=[
    ('📱 Eén apparaat', 'Naast elkaar', 'Op dezelfde telefoon of tablet, dicht tegen elkaar aan: de illustratie vult het scherm en de tekst staat eronder, als ondertitel, zodat jij hardop kunt voorlezen. Niets te koppelen — openen en lezen.', 'Vader en zoon dicht tegen elkaar aan, lezend op dezelfde telefoon'),
    ('📱📱 Twee apparaten', 'Op afstand', 'Een code van 6 tekens of een QR-code koppelt de telefoon of tablet van het kind eenmalig aan je account. Elke pagina die je omslaat, verschijnt meteen aan de andere kant, met jouw stem live, en je gezicht als je wilt, via het gratis gesprek in de app — of via de telefoon.', 'Vader en zoon, ieder met een telefoon, verbonden'),
  ],
  como_nota='Naast elkaar begonnen en pakt je kind daarna zijn eigen tablet? Het lezen gaat vanzelf verder op beide apparaten, op dezelfde pagina.',
  # Voz e vídeo grátis e ilimitados (D-SITE-7)
  voz_sob='Spraak- en video-oproep', voz_h2='Voorlezen en elkaar in de ogen kijken. Gratis en onbeperkt.',
  voz_p='Tijdens het lezen start je met één tik het gesprek en met een tweede de video: je kind hoort je stem en ziet je gezicht in een hoekje van het scherm, terwijl de illustraties de pagina volgen die jij omslaat.',
  voz_itens=[
    ('Gratis en onbeperkt', 'Spraak en video zonder minutenlimiet, bij elk abonnement, ook bij de gratis toegang. Bel wanneer je wilt terwijl jullie de app gebruiken.'),
    ('Alleen jij zet het aan en uit', 'Het kind heeft geen cameraknop en ziet zichzelf altijd in een hoekje van het scherm als de camera aan staat.'),
    ('Niemand neemt op, ook wij niet', 'Spraak en beeld gaan rechtstreeks van het ene apparaat naar het andere, versleuteld. Daarna blijft er niets bewaard.'),
  ],
  mov_sob="✨ In motion", mov_h2="De illustraties komen tot leven — en de stem blijft de jouwe.",
  mov_p="In verhalen met een ✨ staat de illustratie niet stil. Ze ademt: de camera komt langzaam dichterbij, de scène gaat open. Je kind kijkt mee alsof het een kleine film is — alleen vertel jij het verhaal, live.",
  mov_lista=["De beweging is <strong>altijd zonder geluid</strong>. Er komt geen kunstmatige verteller in jouw voorleesmoment.",
             "Jij houdt de regie: de scène gaat pas verder als jij de pagina omslaat.",
             "Is de verbinding slecht, dan schakelt het verhaal vanzelf over op de stilstaande versie en loopt het lezen niet vast."],
  mov_nota="Beweging hoort bij het abonnement Vallende Ster. De 3 gratis verhalen hebben het al.",
  cap_classico="Klassiek", cap_mov="In motion", selo_mov="✨ In motion", selo_gratis="Gratis",
  mov_alt="Cover van Baby Luca 01, stilstaand en in beweging",
  quem_sob="Voor wie", quem_h2='Voor iedereen die van een kind houdt — dichtbij of ver weg bij het slapengaan.',
  quem=[('Dicht tegen elkaar aan bij het slapengaan', 'Op dezelfde telefoon, samen in bed: de illustratie vult het scherm en de tekst staat eronder, zodat je voorleest zonder de knuffel los te laten.'),
        ('Zelfde huis, andere kamers', 'Jij op de bank, je kind al in bed: ieder op zijn eigen apparaat, hetzelfde verhaal, jouw stem via het gesprek in de app.'),
        ("Wie voor het werk reist", "Je bent in een andere stad, in een hotelkamer, en het is bedtijd. Het voorlezen gaat gewoon door."),
        ("Opa's en oma's die ver weg wonen", "Oma leest, het kleinkind ziet de illustraties en haar gezicht in een hoekje van het scherm. Geen telefoon die je op een boek moet richten."),
        ("Gescheiden ouders", "Op de avonden dat je kind in het andere huis is, blijft voorlezen jullie ritueel — geen gemis."),
        ("Familie in een ander land", "De verhalen zijn in 8 talen te lezen. De volwassene kiest de leestaal en het kind volgt dezelfde illustraties.")],
  est_sob="Verhalen", est_h2="Eigen personages, geschreven en geïllustreerd voor deze app.",
  est_p="Geen standaardwerk: elk personage is hier ontstaan. Korte verhalen: de meeste lees je in 5 minuten of minder voor. Tik op een cover om het verhaal te zien.",
  parte_de="Deel {p} van {t}", fila_rotulo="Verhalen met",
  personagens={
    "bebe_luca": ("Baby Luca, de goede zombie", "Een niet-zo-lief zombietje dat alleen het goede wil doen — soms."),
    "veloz": ("Flitsie, de kwieke schildpad", "De schildpad die haar eigen snelheid ontdekte."),
    "fernando_o_lobisomem_vegano": ("Fernando, de veganistische weerwolf", "Een weerwolf die dol is op bietjes en op de natuur."),
    "dudu": ("Dudu, de dwarsligger", "Het jongetje dat overal nee tegen zegt… tot hij zijn ja ontdekt."),
    "homem_catenga": ("Hagedisman", "De held uit het binnenland van Alagoas, in Brazilië."),
  },
  faq_sob="Veelgestelde vragen", faq_h2="Wat mensen vragen voordat ze downloaden.",
  faq=[
    ("Hoe werkt SameSTORY op afstand?", "Je opent het verhaal op je telefoon en slaat de pagina's gewoon om terwijl je hardop voorleest. De telefoon van het kind volgt mee en toont de illustratie van dezelfde pagina, op hetzelfde moment, ook als jullie in verschillende steden zijn."),
    ('Kunnen we ook samen op één apparaat lezen?', 'Ja. Naast elkaar is één telefoon of tablet genoeg: de illustratie vult het scherm en de tekst staat eronder, als ondertitel, zodat de volwassene hardop kan voorlezen. Wil het kind meelezen op zijn eigen apparaat, koppel het dan gewoon; het lezen gaat vanzelf verder op beide.'),
    ("Wordt de stem opgenomen, of is het een automatische verteller?", "Geen van beide. De stem is de jouwe, live. SameSTORY gebruikt geen kunstmatige verteller en neemt geluid en beeld van het gesprek nooit op."),
    ("Moet het kind een account aanmaken?", "Nee. Alleen de verantwoordelijke volwassene heeft een account. Het apparaat van het kind wordt gekoppeld met een code en vraagt geen naam, e-mail, wachtwoord of andere persoonsgegevens."),
    ("Is het gratis?", "Drie verhalen zijn gratis, volledig, zonder tijdslimiet en ook in beweging. De volledige catalogus, met bewegende illustraties, zit in het abonnement Vallende Ster, dat de volwassene op elk moment via Google Play kan opzeggen. Bellen met spraak en video is voor iedereen gratis en onbeperkt, met of zonder abonnement."),
    ("Hoe lang duurt een verhaal?", "Niet lang. De verhalen zijn kort: de meeste lees je in 5 minuten of minder voor. Ze passen bij het slapengaan na een drukke dag, in een werkpauze of op reis."),
    ('Kost bellen met spraak en video extra?', 'Nee. Het is voor iedereen gratis en onbeperkt, bij elk abonnement, ook bij de gratis toegang. Alleen de volwassene start het gesprek en zet de video aan, en er wordt niets opgenomen.'),
    ("Wat zijn de verhalen in beweging?", "Dat zijn verhalen waarin de illustraties zachtjes bewegen op het apparaat van het kind, in plaats van stil te staan. De beweging is altijd zonder geluid: de enige stem tijdens het lezen blijft de jouwe, live. Het hoort bij het abonnement Vallende Ster, en de 3 gratis verhalen hebben al beweging."),
    ("In welke talen?", "De verhalen zijn in 8 talen te lezen: Braziliaans Portugees, Europees Portugees, Engels, Spaans, Italiaans, Duits, Frans en Nederlands. Ook de menu's van de app zijn in deze 8 talen beschikbaar."),
    ("Is het geschikt voor opa's en oma's, gescheiden ouders of wie voor het werk reist?", "Ja. SameSTORY is precies voor die situaties gemaakt: voor elke volwassene die van een kind houdt en bij het slapengaan ver weg is."),
  ],
  avisar_h2="De app komt eraan.", avisar_p="Laat je e-mailadres achter en we laten het je weten zodra hij beschikbaar is. Geen spam, geen reclame.",
  avisar_btn="Houd me op de hoogte", avisar_ou="Of mail direct naar",
  # A faixa do fim da página depois do lançamento (D-SITE-8), no lugar do "Avise-me":
  baixar_h2='Vanavond samen lezen.',
  baixar_p='SameSTORY is gratis te downloaden. Drie verhalen en bellen met spraak en video kosten niets.',
  baixar_ou='Vragen? Mail naar',
  mail_assunto="Laat het me weten bij de lancering", mail_corpo="Hoi! Laat het me weten wanneer SameSTORY beschikbaar is.",
  rod_frase="Samen lezen, ook op afstand. Een onafhankelijk project, gemaakt door een vader.",
  rod_app="De app", rod_legal="Juridisch", rod_idiomas="Talen",
  l_voz='Gratis spraak en video',
  l_como="Zo werkt het", l_mov="Verhalen in beweging", l_est="Verhalen", l_faq="Veelgestelde vragen",
  l_sobre="Over ons", l_contato="Contact", l_priv="Privacy", l_termos="Gebruiksvoorwaarden",
  l_excluir="Account verwijderen", l_criancas="Kinderen en gegevens",
  creditos="SameSTORY · Na Mesma Estória. Merk aangevraagd bij het Braziliaanse INPI.",
  social="SameSTORY op",
),
}

# =============================================================================
# FUNÇÕES DE APOIO
# =============================================================================
e = lambda t: html.escape(t, quote=True)   # protege texto que vem de fora (catálogo)

def ordem(s):
    """Ordem da estória dentro do personagem (D-CONT-3): o episodeNumber.
    Ele só ORDENA — não aparece na tela, porque as estórias são independentes."""
    return s.get("episodeNumber") or 0


def texto_da_parte(s, modelo):
    """ "Parte 1 de 3" — só em estória dividida de verdade (D-CONT-3):
    a ficha precisa ter "parte" e "totalPartes" fazendo sentido."""
    p, t = s.get("parte"), s.get("totalPartes")
    if isinstance(p, int) and isinstance(t, int) and t >= 2 and 1 <= p <= t:
        return modelo.format(p=p, t=t)
    return ""

def carregar_estorias():
    """Todas as estórias que podem ter página no site (D-UNI-13):
      · as do catalog.json (as do lançamento), como sempre;
      · as novas, que só existem na nuvem. A ficha delas fica na pasta da
        estória (catalog_entry.json), e o publicar_estoria.py deixa ao lado
        um publicacao.json com o estado. Só entra quem está agendada
        ("em_breve") ou no ar ("publicada"): rascunho e teste ficam fora.
    Se a nova tem data marcada no futuro, ela entra sozinha na EM_BREVE."""
    import datetime
    estorias = json.loads(CATALOGO.read_text(encoding="utf-8"))["stories"]
    ids = {s["id"] for s in estorias}
    agora = datetime.datetime.now(datetime.timezone.utc)
    for arquivo in sorted(PASTA_ESTORIAS.glob("*/catalog_entry.json")):
        recado = arquivo.with_name("publicacao.json")
        if arquivo.parent.name in ids or not recado.exists():
            continue
        situacao = json.loads(recado.read_text(encoding="utf-8"))
        if situacao.get("status") not in ("em_breve", "publicada"):
            continue
        s = json.loads(arquivo.read_text(encoding="utf-8"))
        estorias.append(s)
        data = situacao.get("publicarEm")
        if data and _data_de_brasilia(data) > agora:
            EM_BREVE.setdefault(s["id"], data)
    return estorias


def incluir_universos_novos(estorias):
    """Põe na página os personagens que chegaram pela nuvem (D-UNI-13), na
    frente dos 5 do lançamento. Só entra quem já tem estória no site. O nome
    e a descrição, nos 8 idiomas, vêm da ficha universos/<id>/universo.json."""
    com_estoria = {s["characterId"] for s in estorias}
    novos = []
    for arquivo in PASTA_UNIVERSOS.glob("*/universo.json"):
        u = json.loads(arquivo.read_text(encoding="utf-8"))
        if u["id"] in com_estoria and u["id"] not in PERSONAGENS:
            novos.append(u)
    novos.sort(key=lambda u: (u["ordem"], u["id"]))
    for u in novos:
        for cod in ORDEM:
            sufixo = "" if cod == "pt" else "_" + cod
            desc = u["description" + sufixo].strip()
            if desc[-1] not in ".!?…":
                desc += "."                  # no site, a descrição é uma frase
            TEXTOS[cod]["personagens"][u["id"]] = (u["fullName" + sufixo], desc)
    PERSONAGENS[:0] = [u["id"] for u in novos]
    for pid in sorted(com_estoria - set(PERSONAGENS)):
        print(f"  ⚠️  há estória do personagem \"{pid}\", mas não achei a ficha dele: fica sem fileira")


# Roda no Python da "caixinha" do app, que tem a biblioteca de imagem.
#   capa ...... a capa inteira, reduzida;
#   retrato ... o quadrado de cima, na largura do personagem (cabeça e
#               tronco), sobre fundo branco — como os 5 do lançamento.
_FAZER_IMAGEM = """
import sys
from PIL import Image
modo, origem, destino, lado = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
img = Image.open(origem)
if modo == 'retrato':
    img = img.convert('RGBA')
    esq, topo, dir_, base = img.getchannel('A').getbbox()
    tam = min(dir_ - esq, base - topo)
    meio = (esq + dir_) // 2
    img = img.crop((meio - tam // 2, topo, meio - tam // 2 + tam, topo + tam))
    fundo = Image.new('RGBA', img.size, (255, 255, 255, 255))
    fundo.alpha_composite(img)
    img = fundo
img.convert('RGB').resize((lado, lado), Image.LANCZOS).save(destino, 'WEBP', quality=82, method=6)
"""


def garantir_imagens(estorias):
    """Faz as imagens que FALTAM: a miniatura da capa de cada estória e o
    retrato de cada personagem. O que já existe nunca é tocado (para refazer
    uma, apague o arquivo dela e rode de novo)."""
    import subprocess
    pedidos = [("capa", PASTA_ESTORIAS / s["folder"] / "cover.webp",
                SITE / "img" / "capas" / f"{s['id']}.webp", 360) for s in estorias]
    pedidos += [("retrato", PASTA_UNIVERSOS / pid / "avatar.webp",
                 SITE / "img" / "personagens" / f"{pid}.webp", 240) for pid in PERSONAGENS]
    python = APP / "scripts" / ".venv" / "bin" / "python"
    for modo, origem, destino, lado in pedidos:
        if destino.exists():
            continue
        feito = origem.exists() and python.exists() and subprocess.run(
            [str(python), "-c", _FAZER_IMAGEM, modo, str(origem), str(destino), str(lado)]
        ).returncode == 0
        print(f"  🖼️  {destino.relative_to(SITE)} criada" if feito else
              f"  ⚠️  falta {destino.relative_to(SITE)} e não consegui criar (origem: {origem})")


def fileiras_de_estorias(cod, T, catalogo):
    """Uma fileira por personagem: retrato + nome + capas que rolam para o lado,
    como os carrosséis da Biblioteca do app."""
    sufixo = "" if cod == "pt" else "_" + cod
    blocos = []
    for pid in PERSONAGENS:
        estorias = sorted((s for s in catalogo if s["characterId"] == pid), key=ordem)
        if not estorias:
            continue
        nome, desc = T["personagens"][pid]
        cartoes = []
        for s in estorias:
            titulo = s.get("title" + sufixo) or s["title"]
            parte = texto_da_parte(s, T["parte_de"])
            # Só o selo "Grátis" nos cartões (D-SITE-4): toda estória tem
            # movimento, então o selo "Em movimento" só poluía as capas.
            selos = ""
            if s.get("tier") == "free":
                selos += f'<span class="selo selo-gratis">{T["selo_gratis"]}</span>'
            # D-SITE-10: estória agendada ganha "Em breve · 1 jan.", que
            # some sozinho na hora da liberação (data-ate, em UTC).
            if s["id"] in EM_BREVE:
                selos += (f'<span class="selo selo-embreve" data-ate="{hora_da_liberacao_utc(s["id"])}">'
                          f'{e(TEXTOS_EM_BREVE[cod]["selo"])} · {e(data_no_idioma(s["id"], cod))}</span>')
            # A capa leva à estória no MESMO idioma da página (D-SITE-5):
            # /e/<id>/ em português, /e/<id>/en/ em inglês, e assim por diante.
            destino = f'/e/{s["id"]}/' + (f"{PASTA[cod]}/" if PASTA[cod] else "")
            cartoes.append(f'''        <a class="capa-card" href="{destino}">
          <span class="capa-img"><img src="/img/capas/{s["id"]}.webp" alt="" width="360" height="360" loading="lazy" decoding="async">{('<span class="selos">' + selos + '</span>') if selos else ''}</span>
          <strong>{e(titulo)}</strong>{('<small>' + parte + '</small>') if parte else ''}
        </a>''')
        blocos.append(f'''    <div class="serie">
      <div class="serie-topo">
        <img src="/img/personagens/{pid}.webp" alt="" width="240" height="240" class="retrato" loading="lazy" decoding="async">
        <div>
          <h3>{e(nome)}</h3>
          <p>{e(desc)}</p>
        </div>
      </div>
      <div class="fileira" role="list" aria-label="{e(T["fila_rotulo"] + " " + nome)}">
{chr(10).join(cartoes)}
      </div>
    </div>''')
    return "\n".join(blocos)

def desenhos_da_vitrine(catalogo, quantos=6):
    """Os desenhos de colorir que a seção "Para imprimir" da página principal
    mostra (D-SITE-11): as 3 grátis primeiro, depois um de cada personagem
    que ainda não apareceu, e por fim os outros, até completar."""
    pode = sorted((s for s in catalogo if "colorir" in itens_para_imprimir(s)), key=ordem_na_vitrine)
    escolha = [s for s in pode if s.get("tier") == "free"][:quantos]
    vistos = {s["characterId"] for s in escolha}
    for s in pode:                                     # um de cada personagem
        if len(escolha) < quantos and s["characterId"] not in vistos:
            escolha.append(s)
            vistos.add(s["characterId"])
    for s in pode:                                     # e completa, se faltar
        if len(escolha) < quantos and s not in escolha:
            escolha.append(s)
    return escolha


def cartoes_de_desenho(cod, estorias, recuo="        "):
    """Cartões "folha de papel" com o desenho de colorir de cada estória.
    O toque abre o PDF da folha (A4) numa aba nova. Usado na página
    principal; a galeria (gerar_paginas_estorias.py) usa o mesmo desenho."""
    sufixo = "" if cod == "pt" else "_" + cod
    TI = TEXTOS_IMPRIMIR[cod]
    cartoes = []
    for s in estorias:
        titulo = s.get("title" + sufixo) or s["title"]
        cartoes.append(
            f'{recuo}<a class="desenho-card" href="/imprimir/{s["id"]}/colorir.pdf" target="_blank" rel="noopener"'
            f' aria-label="{e(TI["colorir"] + ": " + titulo)} (PDF)">\n'
            f'{recuo}  <span class="desenho-img"><img src="{imagem_de_colorir(s)}" alt="" width="360" height="480" loading="lazy" decoding="async"></span>\n'
            f'{recuo}  <strong>{e(titulo)}</strong>\n'
            f'{recuo}</a>')
    return "\n".join(cartoes)


def faixa_idiomas(cod):
    """A mesma faixa de troca de idioma das políticas, com as 8 páginas.
    O data-idioma é a marca que o script usa para LEMBRAR a escolha (D-SITE-9)."""
    links = []
    for c in ORDEM:
        atual = ' class="atual" aria-current="page"' if c == cod else ''
        links.append(f'<a href="{CAMINHO[c]}" hreflang="{TEXTOS[c]["html_lang"]}" lang="{TEXTOS[c]["html_lang"]}" data-idioma="{c}"{atual}>{NOME_IDIOMA[c]}</a>')
    return "\n  ".join(links)

def json_ld(cod, T, V):
    """Ficha para o Google. As perguntas são EXATAMENTE as da tela (o Google compara).
    V é o vídeo da página (D-SITE-6): a ficha "VideoObject" deixa o Google
    mostrar o vídeo nos resultados de busca."""
    url = DOMINIO + CAMINHO[cod]
    dados = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": DOMINIO + "/#organizacao", "name": "SameSTORY",
         "alternateName": "Na Mesma Estória", "url": DOMINIO + "/", "logo": DOMINIO + "/logo.png",
         "description": T["org_desc"], "email": EMAIL,
         "contactPoint": {"@type": "ContactPoint", "contactType": "customer support",
                          "email": "support@samestoryapp.com",
                          "availableLanguage": ["Portuguese", "English", "Spanish"]},
         "sameAs": ["https://www.instagram.com/SameSTORYapp", "https://x.com/SameSTORYapp",
                    "https://www.tiktok.com/@samestoryapp_",
                    # Os dois canais do YouTube (D-SITE-12):
                    CANAL_YOUTUBE_PADRAO, CANAL_YOUTUBE_PT, PERFIL_PINTEREST]},
        {"@type": "WebSite", "@id": url + "#site", "url": url, "name": "SameSTORY",
         "inLanguage": T["html_lang"], "publisher": {"@id": DOMINIO + "/#organizacao"}},
        {"@type": "MobileApplication", "name": "SameSTORY — Na Mesma Estória", "operatingSystem": "Android",
         "applicationCategory": "EducationalApplication",
         "inLanguage": ["pt-BR", "pt-PT", "en", "es", "it", "de", "fr", "nl"],
         "description": T["app_desc"], "url": url, "publisher": {"@id": DOMINIO + "/#organizacao"},
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "BRL", "description": T["offer_desc"]}},
        {"@type": "VideoObject", "@id": url + "#video", "name": V["titulo"],
         "description": T["og_desc"], "thumbnailUrl": DOMINIO + V["miniatura"],
         "uploadDate": V["publicado"], "duration": f"PT{V['segundos']}S",
         "embedUrl": f"https://www.youtube.com/embed/{V['id']}",
         "inLanguage": V["idioma"], "publisher": {"@id": DOMINIO + "/#organizacao"}},
        {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_da_pagina(cod)]},
    ]}
    return json.dumps(dados, ensure_ascii=False, indent=2).replace("</", "<\\/")


# =============================================================================
# BOTÕES DAS LOJAS (D-SITE-8) — só aparecem com APP_PUBLICADO = True
# =============================================================================
def idioma_na_play(cod):
    """O código de idioma que a Play entende no &hl= ("pt_BR", "pt_PT", "en"...).
    Faz a página da loja abrir no mesmo idioma da página do site."""
    return "pt_BR" if cod == "pt" else cod          # "pt_PT" já é o código da Play


def link_play(cod):
    """O endereço da Play com o idioma da página. O "bilhetinho" de origem
    (&referrer=) NÃO entra aqui: quem o põe é o script da página, e só
    quando a pessoa chegou por um link nosso (ver SCRIPT_LOJA)."""
    return f"{LINK_PLAY}&hl={idioma_na_play(cod)}"


def botoes_das_lojas(cod, T, recuo):
    """Os botões de baixar, um por linha: Google Play sempre; App Store só
    se LINK_APP_STORE tiver endereço. São botões de texto com as cores do
    site (não a imagem do selo: as regras do Google e da Apple exigem o
    selo oficial sem alteração, e um botão de texto não corre esse risco).
    O data-loja="play" é a marca que o script usa para achar o botão."""
    linhas = [f'{recuo}<a class="botao" href="{e(link_play(cod))}" data-loja="play">{e(T["btn_play"])}</a>']
    if LINK_APP_STORE:
        linhas.append(f'{recuo}<a class="botao" href="{e(LINK_APP_STORE)}">{e(T["btn_app_store"])}</a>')
    return "\n".join(linhas)


# O script que repassa a ORIGEM da visita para a Play (D-SITE-8).
# Em palavras simples: se a pessoa abriu a página por um link nosso — por
# exemplo o da memória compartilhada, que termina em
#   ?utm_source=samestoryapp&utm_medium=share&utm_campaign=memoria
# — o botão da Play leva junto um "bilhetinho" com esses três dados. Assim
# os relatórios da Play mostram quantas instalações vieram das memórias.
#   · Sem cookie, sem guardar nada: o script só lê o endereço da página.
#   · Origem que não é "samestoryapp": o botão vai SEM bilhete. O app lê o
#     bilhete uma vez só na vida e só aceita a nossa origem (D-COLOR-4);
#     um bilhete de outra origem gastaria essa leitura à toa.
#   · Valores esquisitos (com espaço, símbolo, muito longos): sem bilhete.
#   · O bilhete das páginas de estória é outro e não muda (D-LINK-5).
# Fica fora do MOLDE de propósito: assim as chaves { } não precisam ser
# dobradas aqui.
SCRIPT_LOJA = """
<script>
// 4) Botão da Play (D-SITE-8): repassa a origem da visita, se for nossa.
(function () {
  if (!window.URLSearchParams) return;
  var q = new URLSearchParams(location.search);
  var origem = q.get('utm_source'), meio = q.get('utm_medium'), campanha = q.get('utm_campaign');
  var valido = /^[A-Za-z0-9_-]{1,50}$/;
  if (origem !== 'samestoryapp' || !valido.test(meio || '') || !valido.test(campanha || '')) return;
  var bilhete = 'utm_source=samestoryapp&utm_medium=' + meio + '&utm_campaign=' + campanha;
  var botoes = document.querySelectorAll('a[data-loja="play"]');
  for (var i = 0; i < botoes.length; i++) {
    botoes[i].href = botoes[i].getAttribute('href') + '&referrer=' + encodeURIComponent(bilhete);
  }
})();
</script>"""

# =============================================================================
# IDIOMA PELO NAVEGADOR (D-SITE-9)
#
# Em palavras simples: o site tem duas "portas de entrada", os endereços que
# o app, o QR e os links compartilhados usam: samestoryapp.com/ e
# samestoryapp.com/e/<id>/. Quem chega numa delas VINDO DE FORA do site é
# levado para a versão no idioma do navegador. Se o navegador não estiver
# em nenhum dos 8 idiomas, vai para o INGLÊS (o padrão).
#   · Se a pessoa já escolheu um idioma na faixa (ou numa bandeira), essa
#     escolha vence: fica guardada no navegador dela (só o código, ex. "fr").
#   · Português: só "pt-PT" vai para Portugal; qualquer outro português
#     fica no do Brasil (a mesma regra do app, IdiomasLeitura).
#   · Robôs de busca e quem já está navegando no site não são desviados.
#   · O endereço leva junto o que vem depois do "?" (ex.: a origem da
#     visita da memória compartilhada, D-SITE-8) e do "#".
# Este texto é usado também pelo gerar_paginas_estorias.py (ele importa).
# =============================================================================
CHAVE_IDIOMA = "ss_idioma"     # o nome da gaveta do navegador onde a escolha fica

def script_porta_de_entrada(versoes, aqui):
    """O script que vai no <head> das portas de entrada.
    versoes: {código do idioma: endereço da versão}, com os 8 idiomas.
    aqui:    o código do idioma desta página (ex.: "pt")."""
    return """<script>
// Porta de entrada (D-SITE-9): leva quem chega de fora para o idioma certo.
(function () {
  var versoes = %s, aqui = "%s", padrao = "en";
  var robo = /bot|crawl|spider|slurp|preview|lighthouse|facebookexternalhit|whatsapp|google-inspectiontool|googleother/i.test(navigator.userAgent);
  var veioDoSite = document.referrer.indexOf(location.origin + "/") === 0;
  if (robo || veioDoSite) return;
  // 1) A escolha que a pessoa já fez na faixa de idiomas, se houver.
  var escolha = null;
  try { escolha = localStorage.getItem("%s"); } catch (erro) {}
  // 2) Senão, o primeiro idioma do navegador que o site tem; senão, inglês.
  if (!versoes[escolha]) {
    escolha = padrao;
    var lista = (navigator.languages && navigator.languages.length) ? navigator.languages : [navigator.language || ""];
    for (var i = 0; i < lista.length; i++) {
      var partes = String(lista[i]).toLowerCase().replace("_", "-").split("-");   // "pt-PT" vira ["pt","pt"]
      var cod = partes[0] === "pt" ? (partes[partes.length - 1] === "pt" && partes.length > 1 ? "pt_PT" : "pt") : partes[0];
      if (versoes[cod]) { escolha = cod; break; }
    }
  }
  if (escolha !== aqui) location.replace(versoes[escolha] + location.search + location.hash);
})();
</script>""" % (json.dumps(versoes), aqui, CHAVE_IDIOMA)

# Em toda página com faixa de idiomas: quando a pessoa toca num idioma
# (link com data-idioma), a escolha fica guardada para as próximas visitas.
# Fica fora do MOLDE de propósito (as chaves { } do JavaScript).
SCRIPT_LEMBRAR_IDIOMA = """
<script>
// Lembra o idioma que a pessoa escolheu na faixa (D-SITE-9).
document.addEventListener('click', function (ev) {
  var link = ev.target.closest ? ev.target.closest('a[data-idioma]') : null;
  if (!link) return;
  try { localStorage.setItem('%s', link.getAttribute('data-idioma')); } catch (erro) {}
});
</script>""" % CHAVE_IDIOMA

# =============================================================================
# O MOLDE — o desenho da página. Lacunas no formato {nome} são preenchidas
# pelo script. Chaves de CSS aparecem dobradas ({{ }}) porque o Python usa
# a chave simples para as lacunas.
# =============================================================================
MOLDE = """<!DOCTYPE html>
<!--
  ============================================================================
  SameSTORY — página principal ({nome_idioma})
  ⚠️ NÃO EDITE ESTE ARQUIVO À MÃO: ele é gerado pelo gerar_home.py.
  Para mudar um texto ou o desenho, mude o gerar_home.py e rode de novo.
  Decisões: D-SITE-1 (arte do app) e D-SITE-2 (7 idiomas), no repositório do app.

  COMO A PÁGINA ESTÁ ORGANIZADA:
    1  <head> ............. o que o Google e o WhatsApp leem
    2  Herói ............... a ilustração do onboarding do app
    2b Vídeo ............... o vídeo da Play; o YouTube só carrega no toque
    3  Como funciona ....... as duas formas: lado a lado ou à distância
    3b Voz e vídeo ......... a chamada grátis e ilimitada (D-SITE-7)
    3c Para imprimir ....... páginas de colorir grátis (D-SITE-11)
    4  Em movimento ........ a mesma capa, parada e em vídeo
    5  Para quem é ......... 4 situações
    6  Estórias ............ uma fileira por personagem, com as capas reais
    7  Perguntas ........... também alimenta o Google (JSON-LD)
    8  Avise-me / Baixar ... antes do lançamento, o e-mail; depois, as lojas
    9  Rodapé .............. redes, links legais e os 7 idiomas
  ============================================================================
-->
<html lang="{html_lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
<!-- As 7 versões desta página se apontam umas às outras: assim o Google
     mostra a versão certa para quem busca em cada idioma. -->
{hreflang}
{script_idioma}<meta name="theme-color" content="#1A7A5E">
<!-- Prova para o Pinterest de que o site é nosso (claim do site, 21/12/2026).
     Não apague: sem ela, o Pinterest desfaz a verificação. -->
<meta name="p:domain_verify" content="58771ac7e48f7b23be3918fbd7b391ed"/>
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">

<!-- Prévia no WhatsApp, Instagram e afins (imagem 1200×630, ~120 KB) -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="SameSTORY">
<meta property="og:locale" content="{og_locale}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{og_desc}">
<meta property="og:image" content="{dominio}/og-capa.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{og_alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@SameSTORYapp">
<meta name="twitter:title" content="{og_title}">
<meta name="twitter:description" content="{og_desc}">
<meta name="twitter:image" content="{dominio}/og-capa.jpg">

<!-- Fonte Nunito, a mesma do app -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;700;800;900&display=swap" rel="stylesheet">
<!-- A ilustração do topo é a primeira coisa que aparece: pedimos cedo. -->
<link rel="preload" as="image" href="/img/heroi.webp">

<script type="application/ld+json">
{json_ld}
</script>

<style>
/* ---------- Cores da marca (CLAUDE.md §5) ---------- */
:root {{
  --verde-pai:#1A7A5E; --azul-filho:#2A6DB5; --coral:#E8604C; --dourado:#D4A340;
  --menta:#4ECBA1; --bege:#FAF4EE; --azul-noite:#0D1B2A;
  --ceu-topo:#1B2D4F; --texto:#1B2D4F; --texto-suave:#6F6253; --borda:#E8DDD2;
  --largura-max:1080px; --raio:18px;
}}
* {{ box-sizing:border-box; margin:0; padding:0; }}
html {{ scroll-behavior:smooth; }}
html, body {{ overflow-x:hidden; max-width:100%; }}   /* nada empurra a página para o lado */
img, video {{ max-width:100%; height:auto; display:block; }}
body {{ font-family:'Nunito',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
  background:var(--bege); color:var(--texto); line-height:1.6; -webkit-font-smoothing:antialiased; }}
.faixa {{ padding:72px 24px; }}
.interno {{ max-width:var(--largura-max); margin:0 auto; }}
/* clamp(mínimo, ideal, máximo): o tamanho acompanha a tela, sem pixel fixo */
h1 {{ font-size:clamp(30px,6vw,50px); font-weight:900; line-height:1.12; letter-spacing:-0.02em; }}
h2 {{ font-size:clamp(24px,4vw,34px); font-weight:900; line-height:1.2; margin-bottom:12px; }}
h3 {{ font-size:19px; font-weight:800; margin-bottom:6px; }}
p  {{ font-size:clamp(15px,2vw,17px); }}
.sobrancelha {{ font-size:12px; font-weight:800; letter-spacing:.14em; text-transform:uppercase;
  color:var(--verde-pai); margin-bottom:10px; }}

/* ---------- Faixa de idiomas (igual à das políticas) ---------- */
/* Sem pontinhos entre os nomes: assim a quebra de linha no celular não
   deixa um "·" solto no começo da linha de baixo. */
.langbar {{ background:#fff; border-bottom:1px solid var(--borda); padding:8px 12px;
  display:flex; flex-wrap:wrap; justify-content:center; gap:2px 16px; font-size:14px; font-weight:700; }}
.langbar a {{ text-decoration:none; color:var(--texto-suave); padding:6px 2px; }}
.langbar a.atual {{ color:var(--verde-pai); text-decoration:underline; }}

/* ---------- Botões (cantos e sombra iguais aos do app) ---------- */
.botao {{ display:inline-block; background:var(--verde-pai); color:#fff; padding:16px 28px;
  border-radius:14px; text-decoration:none; font-size:17px; font-weight:800; min-height:48px;
  box-shadow:0 4px 16px rgba(26,122,94,.28); transition:transform .15s ease, box-shadow .15s ease; }}
.botao:hover {{ transform:translateY(-2px); box-shadow:0 8px 22px rgba(26,122,94,.34); }}
.botao-secundario {{ background:transparent; color:var(--verde-pai); box-shadow:none; border:2px solid var(--verde-pai); }}
.botao-secundario:hover {{ background:rgba(26,122,94,.07); transform:none; box-shadow:none; }}
a:focus-visible, button:focus-visible, summary:focus-visible {{ outline:3px solid var(--coral); outline-offset:3px; border-radius:6px; }}

/* ---------- Herói ---------- */
.heroi {{ background:radial-gradient(900px 420px at 75% 30%, rgba(42,109,181,.10), transparent 70%),
  radial-gradient(800px 380px at 10% 0%, rgba(26,122,94,.10), transparent 65%), var(--bege);
  padding-top:48px; padding-bottom:56px; border-bottom:1px solid var(--borda); }}
.heroi-grade {{ display:grid; grid-template-columns:1fr 1.1fr; gap:40px; align-items:center; }}
.marca-topo {{ display:flex; align-items:center; gap:12px; margin-bottom:18px; }}
.marca-topo img {{ width:52px; height:52px; border-radius:14px; box-shadow:0 3px 10px rgba(13,27,42,.15); }}
.marca-topo span {{ font-weight:900; font-size:21px; }}
.heroi p.chamada {{ font-size:clamp(16px,2.4vw,20px); color:var(--texto-suave); margin:18px 0 28px; max-width:32ch; }}
.acoes {{ display:flex; flex-wrap:wrap; gap:12px; }}
.nota-loja {{ font-size:13.5px; color:var(--texto-suave); margin-top:14px; }}
/* "No iPhone em breve · Avise-me" (D-CAMP-2): discreta, mas fácil de tocar */
.linha-iphone a {{ display:inline-flex; align-items:center; min-height:48px; font-size:15px; font-weight:700; color:var(--verde-pai); }}
.heroi-arte img {{ width:100%; filter:drop-shadow(0 18px 30px rgba(13,27,42,.14)); }}
/* Selo verde do topo que leva às páginas de colorir (D-SITE-11) */
.selo-topo {{ display:inline-flex; align-items:center; min-height:44px; margin-top:12px; padding:8px 16px;
  border-radius:999px; background:rgba(26,122,94,.10); color:var(--verde-pai); font-weight:800;
  font-size:15px; text-decoration:none; }}
.selo-topo:hover {{ background:rgba(26,122,94,.18); }}

/* ---------- Para imprimir (D-SITE-11) ---------- */
/* Fundo de "papel quadriculado", para ficar claro que é coisa de imprimir. */
.faixa-papel {{ background-color:#fff; border-top:1px solid var(--borda); border-bottom:1px solid var(--borda);
  background-image:linear-gradient(rgba(42,109,181,.06) 1px, transparent 1px),
                   linear-gradient(90deg, rgba(42,109,181,.06) 1px, transparent 1px);
  background-size:26px 26px; }}
/* Cada desenho é uma folha branca em pé (3:4), como na galeria do app. */
.desenho-card {{ flex:0 0 clamp(128px,34vw,156px); scroll-snap-align:start; text-decoration:none; color:var(--texto); }}
.desenho-img {{ display:block; aspect-ratio:3/4; background:#fff; border:1px solid var(--borda); border-radius:12px;
  overflow:hidden; box-shadow:0 6px 16px rgba(13,27,42,.10); transition:transform .15s ease; }}
.desenho-img img {{ width:100%; height:100%; object-fit:contain; }}
.desenho-card:hover .desenho-img {{ transform:translateY(-3px) rotate(-1deg); }}
.desenho-card strong {{ display:block; font-size:14px; font-weight:800; line-height:1.25; margin-top:8px; }}
.todas-info {{ font-size:13.5px; color:var(--texto-suave); align-self:center; }}

/* ---------- Vídeo (D-SITE-6) ---------- */
/* Primeiro aparece só a miniatura com o botão ▶ (leve e sem YouTube);
   o player de verdade entra no lugar dela quando a pessoa toca. */
.video-faixa {{ text-align:center; border-bottom:1px solid var(--borda); }}
.video-interno {{ max-width:820px; }}
.video-caixa {{ position:relative; display:block; margin:26px auto 0; border-radius:var(--raio);
  overflow:hidden; aspect-ratio:16/9; background:var(--azul-noite);
  box-shadow:0 14px 34px rgba(13,27,42,.18); }}
.video-caixa img, .video-caixa iframe {{ width:100%; height:100%; object-fit:cover; border:0; display:block; }}
.video-play {{ position:absolute; inset:0; margin:auto; width:clamp(64px,12vw,84px); height:clamp(64px,12vw,84px);
  border-radius:50%; background:var(--verde-pai); display:flex; align-items:center; justify-content:center;
  box-shadow:0 6px 22px rgba(0,0,0,.35); transition:transform .15s ease; }}
.video-play svg {{ width:38%; height:38%; fill:#fff; margin-left:8%; }}
.video-caixa:hover .video-play {{ transform:scale(1.08); }}
.video-nota {{ font-size:13.5px; color:var(--texto-suave); margin-top:12px; }}

/* ---------- Cartões ---------- */
.grade-3 {{ display:grid; grid-template-columns:repeat(3,1fr); gap:20px; margin-top:32px; }}
.grade-2 {{ display:grid; grid-template-columns:repeat(2,1fr); gap:20px; margin-top:32px; }}
.cartao {{ background:#fff; border:1px solid var(--borda); border-radius:var(--raio); padding:24px 22px; }}
.cartao p {{ color:var(--texto-suave); font-size:15px; }}
.passo {{ padding:0; overflow:hidden; display:flex; flex-direction:column; }}
.passo-arte {{ aspect-ratio:4/3; background:linear-gradient(180deg,#fff,var(--bege)); display:flex;
  align-items:center; justify-content:center; overflow:hidden; }}
.passo-arte img {{ width:100%; height:100%; object-fit:cover; }}
.passo-arte img.contida {{ object-fit:contain; padding:14px; }}
.passo-texto {{ padding:20px 22px 24px; }}
/* Rótulo "📱 Um aparelho" / "📱📱 Dois aparelhos" em cima de cada forma */
.forma-rotulo {{ display:inline-block; font-size:12.5px; font-weight:800; color:var(--verde-pai);
  background:rgba(26,122,94,.10); padding:4px 10px; border-radius:999px; margin-bottom:10px; }}
.como-nota {{ margin-top:22px; text-align:center; color:var(--texto-suave); font-weight:700; }}
.passo-num {{ width:32px; height:32px; border-radius:50%; background:var(--verde-pai); color:#fff;
  display:flex; align-items:center; justify-content:center; font-weight:900; font-size:15px; margin-bottom:12px; }}

/* ---------- Em movimento (faixa da noite, como a tela do filho) ---------- */
.faixa-noite {{ background:radial-gradient(1.5px 1.5px at 12% 18%, #fff 50%, transparent 51%),
  radial-gradient(1.5px 1.5px at 78% 12%, #fff 50%, transparent 51%),
  radial-gradient(1px 1px at 88% 70%, #ffffffaa 50%, transparent 51%),
  radial-gradient(1px 1px at 35% 85%, #ffffffaa 50%, transparent 51%),
  linear-gradient(180deg, var(--ceu-topo), var(--azul-noite)); color:#fff; }}
.faixa-noite .sobrancelha {{ color:var(--menta); }}
.faixa-noite h2 {{ color:#fff; }}
.mov-grade {{ display:grid; grid-template-columns:1.05fr 1fr; gap:44px; align-items:center; }}
.mov-lista {{ list-style:none; margin-top:20px; }}
.mov-lista li {{ padding-left:26px; position:relative; margin-bottom:12px; font-size:15.5px; color:rgba(255,255,255,.8); }}
.mov-lista li::before {{ content:''; position:absolute; left:0; top:9px; width:8px; height:8px; border-radius:50%; background:var(--menta); }}
.mov-nota {{ margin-top:20px; font-size:14px; color:rgba(255,255,255,.62); max-width:46ch; }}
.mov-demo {{ display:flex; gap:16px; justify-content:center; }}
.quadro {{ flex:1; max-width:240px; }}
.quadro-caixa {{ position:relative; aspect-ratio:1/1; border-radius:16px; overflow:hidden;
  border:2px solid rgba(255,255,255,.18); background:#16263f; }}
.quadro-caixa img, .quadro-caixa video {{ width:100%; height:100%; object-fit:cover; }}
.quadro-vivo .quadro-caixa {{ border-color:var(--azul-filho); box-shadow:0 0 0 4px rgba(42,109,181,.25); }}
.quadro figcaption {{ text-align:center; margin-top:10px; font-size:12.5px; font-weight:800;
  letter-spacing:.04em; color:rgba(255,255,255,.6); text-transform:uppercase; }}
.quadro-vivo figcaption {{ color:var(--menta); }}

/* ---------- Selos (iguais aos da Biblioteca do app) ---------- */
.selos {{ position:absolute; top:8px; left:8px; display:flex; flex-wrap:wrap; gap:4px; }}
.selo {{ font-size:11px; font-weight:800; letter-spacing:.02em; color:#fff; padding:3px 8px; border-radius:999px; white-space:nowrap; }}
.selo-gratis {{ background:var(--verde-pai); }}
.selo-mov {{ background:var(--azul-filho); }}
.selo-embreve {{ background:var(--azul-noite); }}   /* D-SITE-10: "Em breve · 1 jan." */

/* ---------- Estórias: uma fileira por personagem ---------- */
.serie {{ margin-top:38px; }}
.serie-topo {{ display:flex; align-items:center; gap:16px; margin-bottom:14px; }}
.retrato {{ width:68px; height:68px; flex-shrink:0; object-fit:cover; background:#fff;
  border:3px solid #fff; box-shadow:0 0 0 2px var(--borda); border-radius:50%; }}
.serie-topo h3 {{ margin:0; }}
.serie-topo p {{ font-size:14.5px; color:var(--texto-suave); }}
/* A fileira rola para o lado com o dedo, e "encaixa" em cada capa. */
.fileira {{ display:flex; gap:14px; overflow-x:auto; scroll-snap-type:x mandatory; padding:4px 2px 14px;
  scrollbar-width:thin; }}
.capa-card {{ flex:0 0 clamp(138px,38vw,168px); scroll-snap-align:start; text-decoration:none; color:var(--texto); }}
.capa-img {{ position:relative; display:block; border-radius:16px; overflow:hidden; aspect-ratio:1/1;
  box-shadow:0 6px 18px rgba(13,27,42,.12); background:#eee; transition:transform .15s ease; }}
.capa-img img {{ width:100%; height:100%; object-fit:cover; }}
.capa-card:hover .capa-img {{ transform:translateY(-3px); }}
.capa-card strong {{ display:block; font-size:14.5px; font-weight:800; line-height:1.25; margin-top:8px; }}
.capa-card small {{ color:var(--texto-suave); font-size:12.5px; }}

/* ---------- Perguntas ---------- */
.faq {{ margin-top:28px; }}
.faq details {{ border-bottom:1px solid var(--borda); padding:18px 0; }}
.faq summary {{ font-weight:800; font-size:17px; cursor:pointer; list-style:none; display:flex;
  justify-content:space-between; align-items:center; gap:16px; min-height:48px; }}
.faq summary::-webkit-details-marker {{ display:none; }}
.faq summary::after {{ content:'+'; color:var(--verde-pai); font-size:24px; font-weight:900; }}
.faq details[open] summary::after {{ content:'−'; }}
.faq details p {{ margin-top:10px; color:var(--texto-suave); max-width:68ch; }}

/* ---------- Avise-me ---------- */
.avisar {{ text-align:center; background:#fff; border-top:1px solid var(--borda); }}
/* A turma de personagens, lado a lado, em cima do convite */
.turma {{ display:flex; justify-content:center; margin-bottom:18px; }}
.turma img {{ width:clamp(54px,14vw,76px); height:clamp(54px,14vw,76px); object-fit:cover;
  border-radius:50%; background:#fff; border:3px solid #fff;
  box-shadow:0 4px 12px rgba(13,27,42,.12); margin-left:-10px; }}
.turma img:first-child {{ margin-left:0; }}

/* ---------- Rodapé ---------- */
.rodape {{ background:var(--azul-noite); color:rgba(255,255,255,.66); padding:54px 24px 34px; }}
.rodape a {{ color:rgba(255,255,255,.85); text-decoration:none; }}
.rodape a:hover {{ color:#fff; text-decoration:underline; }}
.rodape-grade {{ display:grid; grid-template-columns:2fr 1fr 1fr 1fr; gap:32px; }}
.rodape h4 {{ color:#fff; font-size:14px; font-weight:800; margin-bottom:12px; letter-spacing:.04em; text-transform:uppercase; }}
.rodape ul {{ list-style:none; }}
.rodape li {{ margin-bottom:8px; font-size:14.5px; }}
.rodape .marca {{ display:flex; align-items:center; gap:10px; margin-bottom:12px; }}
.rodape .marca img {{ width:40px; height:40px; border-radius:11px; }}
.sociais {{ display:flex; flex-wrap:wrap; gap:10px; margin-top:16px; }}   /* 6 ícones: em tela estreita, quebram de linha */
.sociais a {{ width:48px; height:48px; border-radius:12px; background:rgba(255,255,255,.08);
  display:flex; align-items:center; justify-content:center; }}
.sociais a:hover {{ background:var(--verde-pai); }}
.sociais svg {{ width:20px; height:20px; fill:#fff; }}
.creditos {{ margin-top:34px; padding-top:22px; border-top:1px solid rgba(255,255,255,.10); font-size:13px; }}

/* ---------- Celular: tudo em uma coluna ---------- */
@media (max-width:860px) {{
  .faixa {{ padding:48px 20px; }}
  .heroi-grade, .grade-3, .grade-2, .mov-grade {{ grid-template-columns:1fr; }}
  .heroi-arte {{ order:-1; }}            /* no celular, a ilustração vem primeiro */
  .heroi p.chamada {{ max-width:none; }}
  .acoes .botao {{ width:100%; text-align:center; }}
  .rodape-grade {{ grid-template-columns:1fr 1fr; }}
  .rodape-grade > div:first-child {{ grid-column:1 / -1; }}
  h1, h2 {{ overflow-wrap:break-word; }}
}}
/* Em celular não existe "passar o mouse": o efeito ficaria grudado no toque. */
@media (hover:none) {{
  .botao:hover {{ transform:none; box-shadow:0 4px 16px rgba(26,122,94,.28); }}
  .capa-card:hover .capa-img {{ transform:none; }}
  .desenho-card:hover .desenho-img {{ transform:none; }}
  .sociais a:hover {{ background:rgba(255,255,255,.08); }}
}}
/* Quem pediu "reduzir movimento" no aparelho não vê animação nem vídeo rodando. */
@media (prefers-reduced-motion:reduce) {{
  * {{ animation:none !important; transition:none !important; }}
  html {{ scroll-behavior:auto; }}
}}
</style>
</head>
<body>

<nav class="langbar" aria-label="{idiomas_rotulo}">
  {faixa_idiomas}
</nav>

<!-- ===================== HERÓI ===================== -->
<header class="faixa heroi">
  <div class="interno heroi-grade">
    <div>
      <div class="marca-topo">
        <img src="/img/icone.webp" alt="" width="128" height="128">
        <span>SameSTORY</span>
      </div>
      <h1>{h1}</h1>
      <p class="chamada">{chamada}</p>
      <div class="acoes">
        <!-- Antes do lançamento: "Avise-me". Depois: os botões das lojas.
             Quem escolhe é a chave APP_PUBLICADO do gerar_home.py (D-SITE-8). -->
{botoes_topo}
        <a class="botao botao-secundario" href="#como-funciona">{btn_como}</a>
      </div>
      <p class="nota-loja">{nota}</p>
{linha_iphone}      <!-- D-SITE-11: o destaque das páginas de colorir, já no topo -->
      <a class="selo-topo" href="#imprimir">{imp_selo_topo}</a>
    </div>
    <div class="heroi-arte">
      <img src="/img/heroi.webp" alt="{heroi_alt}" width="1000" height="659" fetchpriority="high">
    </div>
  </div>
</header>

<main>
<!-- ===================== VÍDEO (D-SITE-6) =====================
     O botão é um link comum para o vídeo no YouTube: funciona até sem
     JavaScript. Com JavaScript, o toque troca a miniatura pelo player
     (youtube-nocookie), sem sair da página. Antes do toque, nada do
     YouTube é carregado: nem cookie, nem conexão. -->
<section class="faixa video-faixa" id="video" aria-labelledby="video-titulo">
  <div class="interno video-interno">
    <p class="sobrancelha">{vid_sob}</p>
    <h2 id="video-titulo">{vid_h2}</h2>
    <a class="video-caixa" id="video-yt" href="https://www.youtube.com/watch?v={vid_id}"
       data-id="{vid_id}" data-titulo="{vid_titulo}" target="_blank" rel="noopener" aria-label="{vid_play}">
      <img src="{vid_miniatura}" alt="" width="1280" height="720" loading="lazy" decoding="async">
      <span class="video-play" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 3.5v17L20 12z"/></svg></span>
    </a>
    <p class="video-nota">{vid_nota_final}</p>
    <!-- O canal do YouTube do idioma da página (D-SITE-12): um link comum. -->
    <p class="video-nota"><a href="{yt_canal_link}" target="_blank" rel="noopener" style="color:var(--verde-pai); font-weight:800">{yt_canal} →</a></p>
  </div>
</section>

<!-- ===================== COMO FUNCIONA ===================== -->
<section class="faixa" id="como-funciona" style="background:#fff; border-bottom:1px solid var(--borda)">
  <div class="interno">
    <p class="sobrancelha">{como_sob}</p>
    <h2>{como_h2}</h2>
    <div class="grade-2">
{passos}
    </div>
    <p class="como-nota">{como_nota}</p>
  </div>
</section>

<!-- ===================== VOZ E VÍDEO (D-SITE-7) =====================
     A chamada de voz e vídeo é grátis e ilimitada para todos: é o
     destaque do app desde que a voz deixou de passar pela Agora.
     Três cartões: grátis e sem limite · só o adulto liga · ninguém grava. -->
<section class="faixa" id="voz-video">
  <div class="interno">
    <p class="sobrancelha">{voz_sob}</p>
    <h2>{voz_h2}</h2>
    <p style="color:var(--texto-suave); margin-top:12px; max-width:62ch">{voz_p}</p>
    <div class="grade-3">
{voz_itens}
    </div>
  </div>
</section>

<!-- ===================== PARA IMPRIMIR (D-SITE-11) =====================
     O destaque das páginas de colorir: grátis, de todas as histórias
     publicadas, sem cadastro e sem o app (serve também a quem tem iPhone).
     Cada desenho abre o PDF da folha; o botão leva à galeria completa. -->
<section class="faixa faixa-papel" id="imprimir">
  <div class="interno">
    <p class="sobrancelha">{imp_sob}</p>
    <h2>{imp_h2}</h2>
    <p style="color:var(--texto-suave); max-width:62ch; margin-top:10px">{imp_p}</p>
    <div class="fileira" style="margin-top:24px" role="list" aria-label="{imp_titulo}">
{imp_desenhos}
    </div>
    <div class="acoes" style="margin-top:20px">
      <a class="botao" href="{imp_link}">{imp_btn}</a>
{imp_todas}
    </div>
  </div>
</section>

<!-- ===================== EM MOVIMENTO =====================
     Regra de posicionamento: o movimento é o SEGUNDO argumento, nunca o
     primeiro. O título amarra movimento + a voz do adulto numa frase só. -->
<section class="faixa faixa-noite" id="movimento">
  <div class="interno mov-grade">
    <div>
      <p class="sobrancelha">{mov_sob}</p>
      <h2>{mov_h2}</h2>
      <p style="color:rgba(255,255,255,.78); margin-top:12px">{mov_p}</p>
      <ul class="mov-lista">
{mov_lista}
      </ul>
      <p class="mov-nota">{mov_nota}</p>
    </div>
    <div class="mov-demo" role="img" aria-label="{mov_alt}">
      <figure class="quadro">
        <div class="quadro-caixa"><img src="/img/movimento-classico.webp" alt="" width="560" height="560" loading="lazy"></div>
        <figcaption>{cap_classico}</figcaption>
      </figure>
      <figure class="quadro quadro-vivo">
        <div class="quadro-caixa">
          <!-- O vídeo de capa da Bebê Luca 01: mudo, em laço, só começa
               quando aparece na tela (ver o script no fim da página). -->
          <video id="video-mov" muted loop playsinline preload="none" poster="/img/movimento-classico.webp"
                 src="/e/bebe_luca_zumbi_do_bem_01/cover.mp4" aria-hidden="true"></video>
          <span class="selos"><span class="selo selo-mov">{selo_mov}</span></span>
        </div>
        <figcaption>{cap_mov}</figcaption>
      </figure>
    </div>
  </div>
</section>

<!-- ===================== PARA QUEM É ===================== -->
<section class="faixa">
  <div class="interno">
    <p class="sobrancelha">{quem_sob}</p>
    <h2>{quem_h2}</h2>
    <div class="grade-2">
{quem}
    </div>
  </div>
</section>

<!-- ===================== ESTÓRIAS =====================
     Liga a página principal às 25 páginas /e/<id> (bom para o Google) e
     mostra as capas reais, como a Biblioteca do app. -->
<section class="faixa" id="estorias" style="background:#fff; border-top:1px solid var(--borda)">
  <div class="interno">
    <p class="sobrancelha">{est_sob}</p>
    <h2>{est_h2}</h2>
    <p style="color:var(--texto-suave); max-width:62ch; margin-top:10px">{est_p}</p>
{fileiras}
  </div>
</section>

<!-- ===================== PERGUNTAS =====================
     O texto daqui é o MESMO do JSON-LD do <head> (o script gera os dois
     da mesma fonte, então nunca divergem). -->
<section class="faixa" id="perguntas" style="border-top:1px solid var(--borda)">
  <div class="interno">
    <p class="sobrancelha">{faq_sob}</p>
    <h2>{faq_h2}</h2>
    <div class="faq">
{faq}
    </div>
  </div>
</section>

<!-- ===================== AVISE-ME / BAIXAR (D-SITE-8) =====================
     Antes do lançamento: um link "mailto" abre o e-mail do visitante já
     preenchido. Depois do lançamento: os botões das lojas. Nos dois casos,
     o endereço fica escrito embaixo para quem não tem programa de e-mail. -->
<section class="faixa avisar" id="{fim_id}">
  <div class="interno" style="max-width:640px">
    <div class="turma" aria-hidden="true">
{turma}
    </div>
    <h2>{fim_h2}</h2>
    <p style="color:var(--texto-suave); margin:14px 0 26px">{fim_p}</p>
{botoes_fim}
    <p style="color:var(--texto-suave); font-size:14px; margin-top:16px">
      {fim_ou} <a href="mailto:{email}" style="color:var(--verde-pai); font-weight:800">{email}</a>
    </p>
  </div>
</section>
</main>

<!-- ===================== RODAPÉ ===================== -->
<footer class="rodape">
  <div class="interno">
    <div class="rodape-grade">
      <div>
        <div class="marca"><img src="/img/icone.webp" alt="" width="128" height="128"><strong style="color:#fff; font-size:18px">SameSTORY</strong></div>
        <p style="font-size:14.5px; max-width:34ch">{rod_frase}</p>
        <div class="sociais">
          <a href="https://www.instagram.com/SameSTORYapp" rel="me noopener" target="_blank" aria-label="{social} Instagram">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.16c3.2 0 3.58.01 4.85.07 1.17.05 1.8.25 2.23.41.56.22.96.48 1.38.9.42.42.68.82.9 1.38.16.42.36 1.06.41 2.23.06 1.27.07 1.65.07 4.85s-.01 3.58-.07 4.85c-.05 1.17-.25 1.8-.41 2.23-.22.56-.48.96-.9 1.38-.42.42-.82.68-1.38.9-.42.16-1.06.36-2.23.41-1.27.06-1.65.07-4.85.07s-3.58-.01-4.85-.07c-1.17-.05-1.8-.25-2.23-.41-.56-.22-.96-.48-1.38-.9-.42-.42-.68-.82-.9-1.38-.16-.42-.36-1.06-.41-2.23C2.17 15.58 2.16 15.2 2.16 12s.01-3.58.07-4.85c.05-1.17.25-1.8.41-2.23.22-.56.48-.96.9-1.38.42-.42.82-.68 1.38-.9.42-.16 1.06-.36 2.23-.41C8.42 2.17 8.8 2.16 12 2.16zm0 5.68a4.16 4.16 0 100 8.32 4.16 4.16 0 000-8.32zm0 6.86a2.7 2.7 0 110-5.4 2.7 2.7 0 010 5.4zm5.3-7.02a.97.97 0 11-1.94 0 .97.97 0 011.94 0z"/></svg>
          </a>
          <a href="https://x.com/SameSTORYapp" rel="me noopener" target="_blank" aria-label="{social} X">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M18.24 2.25h3.31l-7.23 8.26 8.5 11.24h-6.66l-5.22-6.82-5.96 6.82H1.67l7.73-8.84L1.25 2.25h6.83l4.71 6.23zm-1.16 17.52h1.83L7.02 4.13H5.06z"/></svg>
          </a>
          <a href="https://www.tiktok.com/@samestoryapp_" rel="me noopener" target="_blank" aria-label="{social} TikTok">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.6 5.82a4.28 4.28 0 01-1.06-2.82h-3.2v12.9a2.6 2.6 0 11-1.87-2.5V10.1a5.77 5.77 0 105.07 5.73V9.4a7.42 7.42 0 004.33 1.39V7.6a4.3 4.3 0 01-3.27-1.78z"/></svg>
          </a>
          <!-- YouTube (D-SITE-12): @samestoryappbr no português, @samestoryapp nos outros -->
          <a href="{yt_canal_link}" rel="me noopener" target="_blank" aria-label="{social} YouTube">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M23.5 6.2a3 3 0 00-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 00.5 6.2 31.4 31.4 0 000 12a31.4 31.4 0 00.5 5.8 3 3 0 002.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 002.1-2.1A31.4 31.4 0 0024 12a31.4 31.4 0 00-.5-5.8zM9.6 15.6V8.4l6.3 3.6-6.3 3.6z"/></svg>
          </a>
          <!-- Pinterest (D-SITE-12, 21/12/2026): um perfil só, em inglês, para todos os idiomas -->
          <a href="{pinterest}" rel="me noopener" target="_blank" aria-label="{social} Pinterest">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 0C5.37 0 0 5.37 0 12c0 5.08 3.16 9.43 7.63 11.17-.1-.95-.2-2.4.04-3.44.22-.94 1.41-5.97 1.41-5.97s-.36-.72-.36-1.78c0-1.67.97-2.91 2.17-2.91 1.02 0 1.52.77 1.52 1.69 0 1.03-.66 2.57-.99 4-.29 1.19.6 2.17 1.77 2.17 2.13 0 3.77-2.25 3.77-5.5 0-2.87-2.06-4.88-5.01-4.88-3.41 0-5.42 2.56-5.42 5.21 0 1.03.4 2.14.89 2.74.1.12.11.22.08.35l-.33 1.36c-.05.22-.17.27-.4.16-1.5-.7-2.44-2.89-2.44-4.65 0-3.79 2.75-7.26 7.93-7.26 4.16 0 7.4 2.97 7.4 6.93 0 4.14-2.61 7.46-6.23 7.46-1.22 0-2.36-.63-2.75-1.38l-.75 2.85c-.27 1.04-1 2.35-1.49 3.15 1.12.35 2.31.53 3.55.53 6.63 0 12-5.37 12-12S18.63 0 12 0z"/></svg>
          </a>
        </div>
      </div>
      <div>
        <h4>{rod_app}</h4>
        <ul>
          <li><a href="#como-funciona">{l_como}</a></li>
          <li><a href="#voz-video">{l_voz}</a></li>
          <li><a href="#movimento">{l_mov}</a></li>
          <li><a href="#estorias">{l_est}</a></li>
          <li><a href="{imp_link}">{imp_titulo}</a></li>
          <li><a href="#perguntas">{l_faq}</a></li>
          <li><a href="/{a_sobre}">{l_sobre}</a></li>
          <li><a href="mailto:{email}">{l_contato}</a></li>
        </ul>
      </div>
      <div>
        <h4>{rod_legal}</h4>
        <ul>
          <li><a href="/{a_priv}">{l_priv}</a></li>
          <li><a href="/{a_termos}">{l_termos}</a></li>
          <li><a href="/{a_excluir}">{l_excluir}</a></li>
          <li><a href="/{a_criancas}">{l_criancas}</a></li>
        </ul>
      </div>
      <div>
        <h4>{rod_idiomas}</h4>
        <ul>
{rod_idiomas_lista}
        </ul>
      </div>
    </div>
    <div class="creditos">© <span id="ano">2026</span> {creditos}</div>
  </div>
</footer>

<script>
// 1) O ano do rodapé se atualiza sozinho.
document.getElementById('ano').textContent = new Date().getFullYear();

// 2) O vídeo do "Em movimento" só baixa e roda quando aparece na tela,
//    e nunca para quem pediu "reduzir movimento" no aparelho.
(function () {{
  var video = document.getElementById('video-mov');
  if (!video) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (!('IntersectionObserver' in window)) {{ video.play().catch(function(){{}}); return; }}
  new IntersectionObserver(function (itens) {{
    itens.forEach(function (item) {{
      if (item.isIntersecting) video.play().catch(function(){{}});
      else video.pause();
    }});
  }}, {{ threshold: 0.35 }}).observe(video);
}})();

// 3) Vídeo da Play (D-SITE-6): no toque, a miniatura vira o player do
//    YouTube, já tocando. Até o toque, nada do YouTube é carregado.
(function () {{
  var link = document.getElementById('video-yt');
  if (!link) return;
  link.addEventListener('click', function (ev) {{
    ev.preventDefault();                               // não abre o YouTube em outra aba
    var player = document.createElement('iframe');
    player.src = 'https://www.youtube-nocookie.com/embed/' + link.dataset.id +
                 '?autoplay=1&rel=0&playsinline=1';    // rel=0: no fim, só vídeos do nosso canal
    player.title = link.dataset.titulo;                // leitor de tela sabe o que é
    player.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    player.allowFullscreen = true;
    var caixa = document.createElement('div');         // mesma caixa 16:9, agora sem link
    caixa.className = 'video-caixa';
    caixa.appendChild(player);
    link.replaceWith(caixa);
    player.focus();
  }});
}})();
</script>{script_lembrar}{script_loja}{script_em_breve}
</body>
</html>
"""

# =============================================================================
# MONTAGEM DE CADA PÁGINA
# =============================================================================
def montar(cod, catalogo):
    T = TEXTOS[cod]
    A = ARQ[cod]
    url = DOMINIO + CAMINHO[cod]
    hreflang = "\n".join(f'<link rel="alternate" hreflang="{TEXTOS[c]["html_lang"]}" href="{DOMINIO}{CAMINHO[c]}">' for c in ORDEM)
    hreflang += f'\n<link rel="alternate" hreflang="x-default" href="{DOMINIO}/en/">'

    # As duas formas de ler (ilustrações das telas do app):
    # lado a lado num aparelho só (home_um_aparelho) e à distância (home_dois_aparelhos).
    imgs = [("/img/forma-juntos.webp", 600, 400), ("/img/passo-parear.webp", 640, 427)]
    passos = []
    for (rotulo, h3, p, alt), (src, w, h) in zip(T["formas"], imgs):
        passos.append(f'''      <div class="cartao passo">
        <div class="passo-arte"><img src="{src}" alt="{e(alt)}" class="contida" width="{w}" height="{h}" loading="lazy" decoding="async"></div>
        <div class="passo-texto">
          <span class="forma-rotulo">{rotulo}</span>
          <h3>{h3}</h3>
          <p>{p}</p>
        </div>
      </div>''')
    quem = "\n".join(f'''      <div class="cartao"><h3>{t}</h3><p>{p}</p></div>''' for t, p in T["quem"])
    faq = "\n".join(f'''      <details{" open" if i == 0 else ""}>
        <summary>{e(q)}</summary>
        <p>{e(a)}</p>
      </details>''' for i, (q, a) in enumerate(faq_da_pagina(cod)))
    mailto = "mailto:%s?subject=%s&body=%s" % (EMAIL, urllib.parse.quote(T["mail_assunto"]), urllib.parse.quote(T["mail_corpo"]))
    rod_idiomas_lista = "\n".join(f'          <li><a href="{CAMINHO[c]}" hreflang="{TEXTOS[c]["html_lang"]}" lang="{TEXTOS[c]["html_lang"]}" data-idioma="{c}">{NOME_IDIOMA[c]}</a></li>' for c in ORDEM)

    campos = {k: v for k, v in T.items() if isinstance(v, str)}
    # textos que entram em atributos HTML precisam de escape
    for k in ("title", "description", "og_title", "og_desc", "og_alt", "heroi_alt", "mov_alt"):
        campos[k] = e(T[k])
    # O vídeo desta página (D-SITE-6): o do idioma, ou o português com aviso.
    V, do_idioma = video_de(cod)
    nota_video = T["vid_nota"] if do_idioma else f'{T["vid_nota"]} {T["vid_outro_idioma"]}'
    campos.update(
        vid_id=V["id"], vid_titulo=e(V["titulo"]), vid_miniatura=V["miniatura"],
        vid_h2=e(T["vid_h2"].format(seg=V["segundos"])), vid_play=e(T["vid_play"]),
        vid_sob=e(T["vid_sob"]), vid_nota_final=e(nota_video),
    )
    campos.update(
        nome_idioma=NOME_IDIOMA[cod], url=url, dominio=DOMINIO, hreflang=hreflang,
        json_ld=json_ld(cod, T, V), faixa_idiomas=faixa_idiomas(cod),
        passos="\n".join(passos), quem=quem, faq=faq,
        # Os três cartões da voz e vídeo (D-SITE-7):
        voz_itens="\n".join(f'      <div class="cartao"><h3>{t}</h3><p>{p}</p></div>' for t, p in T["voz_itens"]),
        mov_lista="\n".join(f"        <li>{li}</li>" for li in T["mov_lista"]),
        fileiras=fileiras_de_estorias(cod, T, catalogo),
        mailto=e(mailto), email=EMAIL,
        turma="\n".join(f'      <img src="/img/personagens/{pid}.webp" alt="" width="240" height="240" loading="lazy">' for pid in PERSONAGENS), rod_idiomas_lista=rod_idiomas_lista,
        a_priv=A["priv"], a_termos=A["termos"], a_excluir=A["excluir"],
        a_criancas=A["criancas"], a_sobre=A["sobre"],
        # Idioma pelo navegador (D-SITE-9): só a página da raiz (a porta de
        # entrada) leva a pessoa para o idioma dela; todas lembram a escolha.
        script_idioma=(script_porta_de_entrada(CAMINHO, cod) + "\n") if CAMINHO[cod] == "/" else "",
        script_lembrar=SCRIPT_LEMBRAR_IDIOMA,
        # D-CAMP-2: a linha do iPhone, só enquanto o app não está na App Store.
        linha_iphone="" if LINK_APP_STORE else
            f'      <p class="linha-iphone"><a href="{LINK_LISTA_IPHONE}">{e(TEXTOS_IPHONE[cod])}</a></p>\n',
        # D-SITE-10: só entra se houver estória agendada na tabela EM_BREVE.
        script_em_breve=SCRIPT_EM_BREVE if EM_BREVE else "",
    )
    # Para imprimir (D-SITE-11) e o canal do YouTube (D-SITE-12):
    TI = TEXTOS_IMPRIMIR[cod]
    com_colorir = [s for s in catalogo if "colorir" in itens_para_imprimir(s)]
    resumo = resumo_todas(cod, len(com_colorir))
    # O botão "imprimir todas" só existe se o PDF com todas as folhas existe.
    imp_todas = "" if not resumo else (
        f'      <a class="botao botao-secundario" href="{ENDERECO_TODAS}" target="_blank" rel="noopener">{e(TI["todas"])}</a>\n'
        f'      <span class="todas-info">{e(resumo)}</span>')
    campos.update(
        imp_titulo=e(TI["titulo"]), imp_sob=e(TI["home_sob"]), imp_h2=e(TI["home_h2"]),
        imp_p=e(TI["home_p"]), imp_btn=e(TI["home_btn"]), imp_link=CAMINHO_IMPRIMIR[cod],
        imp_selo_topo=e(TI["selo_topo"]), imp_todas=imp_todas,
        imp_desenhos=cartoes_de_desenho(cod, desenhos_da_vitrine(catalogo)),
        yt_canal=e(TI["yt_canal"]), yt_canal_link=canal_youtube(cod),
        pinterest=PERFIL_PINTEREST,
    )
    # O topo e o fim da página dependem da chave APP_PUBLICADO (D-SITE-8).
    if APP_PUBLICADO:
        # Depois do lançamento: botões das lojas no topo e no fim. No fim,
        # eles ficam lado a lado e centralizados no computador; no celular,
        # a regra ".acoes .botao" do CSS já os empilha em largura cheia.
        campos.update(
            botoes_topo=botoes_das_lojas(cod, T, " " * 8),
            fim_id="baixar", fim_h2=T["baixar_h2"], fim_p=T["baixar_p"], fim_ou=T["baixar_ou"],
            botoes_fim=('    <div class="acoes" style="justify-content:center">\n'
                        + botoes_das_lojas(cod, T, " " * 6) + "\n    </div>"),
            script_loja=SCRIPT_LOJA,
        )
    else:
        # Antes do lançamento: exatamente a página de antes, com "Avise-me".
        campos.update(
            botoes_topo=f'        <a class="botao" href="#avisar">{T["btn_avisar"]}</a>',
            fim_id="avisar", fim_h2=T["avisar_h2"], fim_p=T["avisar_p"], fim_ou=T["avisar_ou"],
            botoes_fim=f'    <a class="botao" href="{e(mailto)}">{T["avisar_btn"]}</a>',
            script_loja="",
        )
    return MOLDE.format(**campos)


def carimbar_paginas_fixas():
    """Políticas, termos, exclusão de conta, crianças e "Sobre nós" (D-SITE-5).
    Essas páginas não são geradas aqui, mas cada uma ganha, no <head>, um
    "carimbo" entre <!-- seo:inicio --> e <!-- seo:fim --> com:
      · a canônica: o endereço oficial dela (o GitHub também abre a mesma
        página sem o .html, e sem canônica o Google acha que são duas);
      · o hreflang: as 7 versões dela, uma por idioma.
    A cada rodada o carimbo antigo sai e entra o novo, então rodar de novo
    nunca duplica nada. Rodou o gerar_sobre_nos.py? Rode este depois."""
    marca = re.compile(r"\n?<!-- seo:inicio.*?<!-- seo:fim -->\n?", re.S)
    trocadas = 0
    # Só os 7 idiomas que têm página fixa própria (Portugal usa as do Brasil).
    for tipo in ARQ["pt"]:                      # priv, termos, excluir, criancas, sobre
        irmas = "\n".join(f'<link rel="alternate" hreflang="{TEXTOS[c]["html_lang"]}" href="{DOMINIO}/{ARQ[c][tipo]}">' for c in ORDEM_FIXAS)
        irmas += f'\n<link rel="alternate" hreflang="x-default" href="{DOMINIO}/{ARQ["en"][tipo]}">'
        for c in ORDEM_FIXAS:
            arquivo = SITE / ARQ[c][tipo]
            antes = arquivo.read_text(encoding="utf-8")
            if antes.count("</head>") != 1:
                print(f"  ⚠️  {arquivo.name}: não achei um </head> só; carimbo pulado")
                continue
            carimbo = (f'<!-- seo:inicio — posto pelo gerar_home.py (D-SITE-5); não edite à mão -->\n'
                       f'<link rel="canonical" href="{DOMINIO}/{ARQ[c][tipo]}">\n{irmas}\n<!-- seo:fim -->\n')
            # Tira o carimbo antigo (se houver) e põe o novo logo antes do </head>:
            depois = marca.sub("\n", antes).replace("</head>", carimbo + "</head>")
            if depois != antes:
                arquivo.write_text(depois, encoding="utf-8")
                trocadas += 1
    print(f"  ✅ páginas fixas com canônica e hreflang ({trocadas} mudaram)")


def data_da_ultima_mudanca(arquivo):
    """A data em que o arquivo mudou de verdade, para o <lastmod> do sitemap.
    Arquivo com mudança ainda fora do commit → hoje (vai mudar agora);
    senão → a data do último commit que mexeu nele. Assim o Google confia
    na data, em vez de ver "tudo mudou hoje" em toda rodada."""
    import datetime, subprocess
    hoje = datetime.date.today().isoformat()
    rel = str(arquivo.relative_to(SITE))
    pendente = subprocess.run(["git", "status", "--porcelain", "--", rel], cwd=SITE,
                              capture_output=True, text=True).stdout.strip()
    if pendente:
        return hoje
    data = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel], cwd=SITE,
                          capture_output=True, text=True).stdout.strip()
    return data or hoje


def gravar_sitemap(catalogo):
    """Mapa do site para o Google (o robots.txt aponta para ele): as 8 páginas
    principais, as 8 versões de cada estória (D-SITE-5/9), a galeria "Para
    imprimir" e a história na íntegra das grátis (D-SITE-11) e as páginas fixas
    dos 7 idiomas, cada uma com a data da última mudança de verdade."""
    paginas = [(DOMINIO + CAMINHO[c], SITE / CAMINHO[c].lstrip("/") / "index.html") for c in ORDEM]
    for s in catalogo:
        for c in ORDEM:
            sub = f"{PASTA[c]}/" if PASTA[c] else ""
            paginas.append((f"{DOMINIO}/e/{s['id']}/{sub}", SITE / "e" / s["id"] / sub / "index.html"))
    # D-SITE-11: a galeria "Para imprimir" (8 idiomas) e a história na
    # íntegra das grátis (8 versões de cada).
    for c in ORDEM:
        paginas.append((DOMINIO + CAMINHO_IMPRIMIR[c], SITE / CAMINHO_IMPRIMIR[c].strip("/") / "index.html"))
    for s in catalogo:
        if "historia" in itens_para_imprimir(s):
            for c in ORDEM:
                paginas.append((DOMINIO + caminho_ler(s["id"], c), SITE / caminho_ler(s["id"], c).strip("/") / "index.html"))
    for c in ORDEM_FIXAS:
        paginas += [(f"{DOMINIO}/{arq}", SITE / arq) for arq in ARQ[c].values()]
    # A /baixar fica de fora de propósito: é noindex (D-CAMP-2), e página que o
    # Google não deve listar não entra no mapa.
    faltam = [str(a.relative_to(SITE)) for _u, a in paginas if not a.exists()]
    if faltam:
        print("  ⚠️  No sitemap, mas o arquivo não existe:", ", ".join(faltam))
    urls = [u for u, _a in paginas]
    linhas = "\n".join(f"  <url><loc>{u}</loc><lastmod>{data_da_ultima_mudanca(a)}</lastmod></url>"
                       for u, a in paginas if a.exists())
    (SITE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + linhas + "\n</urlset>\n",
        encoding="utf-8")
    print(f"  ✅ sitemap.xml com {len(urls)} endereços")


def main():
    catalogo = [s for s in carregar_estorias() if "dummy" not in s["id"]]
    incluir_universos_novos(catalogo)
    garantir_imagens(catalogo)
    for cod in ORDEM:
        destino = SITE / PASTA[cod] / "index.html" if PASTA[cod] else SITE / "index.html"
        destino.parent.mkdir(exist_ok=True)
        destino.write_text(montar(cod, catalogo), encoding="utf-8")
        print(f"  ✅ {CAMINHO[cod]:5} → {destino.relative_to(SITE)}")
    carimbar_paginas_fixas()      # antes do sitemap: o sitemap olha se o arquivo mudou
    gravar_sitemap(catalogo)
    print(f"\nPronto: {len(ORDEM)} páginas, {len(catalogo)} estórias em cada.")


if __name__ == "__main__":
    main()
