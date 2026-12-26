#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# textos_conversa.py — os textos "Para conversar depois da história" (D-SITE-14)
#
# Este arquivo só guarda TEXTO. Quem monta as páginas é o
# gerar_paginas_estorias.py, que lê daqui. Para mudar uma frase: mude aqui,
# rode o gerador de páginas e depois o gerar_home.py.
#
# Cada história tem três partes, nesta ordem:
#   pergunta ... o subtítulo, escrito como um pai falaria (e buscaria no Google)
#   recado ..... uma ou duas frases curtas, com uma ideia para usar a história
#   conversa ... três perguntas para fazer à criança, sem contar o final
#
# Só em português do Brasil por enquanto. História sem texto aqui continua
# com a página de sempre: nada quebra.
# =============================================================================

CONVERSA_PT = {
    # ---------------------------------------------------------------- DUDU
    "dudu_02_nao_gosta_escovar_os_dentes": {
        "pergunta": "Seu filho também não quer escovar os dentes?",
        "recado": "Leia esta história antes da escovação. São uns 5 minutos. Depois é só perguntar: “Vamos ver se tem obra aí dentro?”",
        "conversa": ["Qual foi a desculpa mais engraçada do Dudu?",
                     "E se tivesse uma obra dentro da sua boca?",
                     "Você acha que ele vai escovar os dentes amanhã?"],
    },
}

# "Mais histórias do Dudu", "da Veloz"...: o nome de cada personagem com a
# palavrinha certa antes. A chave é o characterId da ficha da história.
MAIS_HISTORIAS_PT = {
    "dudu": "do Dudu",
    "bebe_luca": "do Bebê Luca",
    "fernando_o_lobisomem_vegano": "do Fernando",
    "homem_catenga": "do Homem Catenga",
    "veloz": "da Veloz",
}
