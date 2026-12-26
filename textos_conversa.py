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
    "dudu_o_menino_do_contra_01": {
        "pergunta": "Seu filho não quer tomar banho?",
        "recado": "O Dudu ficou três dias sem. Leia antes do banho e depois é só perguntar: “Será que já tem bichinho aí?”",
        "conversa": ["Quantos dias você aguentaria sem banho?",
                     "O que você achou da ideia do pai do Dudu?",
                     "Qual tarefa de casa é a mais chata para você?"],
    },
    "dudu_02_nao_gosta_escovar_os_dentes": {
        "pergunta": "Seu filho também não quer escovar os dentes?",
        "recado": "Leia esta história antes da escovação. São uns 5 minutos. Depois é só perguntar: “Vamos ver se tem obra aí dentro?”",
        "conversa": ["Qual foi a desculpa mais engraçada do Dudu?",
                     "E se tivesse uma obra dentro da sua boca?",
                     "Você acha que ele vai escovar os dentes amanhã?"],
    },
    "dudu_03_vai_ao_supermercado": {
        "pergunta": "Seu filho sabe o que fazer se se perder de você?",
        "recado": "Leia e depois combinem: parar, procurar alguém que trabalha no lugar, de uniforme, e dizer o nome dos pais.",
        "conversa": ["Com quem o Dudu foi falar quando se perdeu?",
                     "Você sabe dizer o nome completo de quem cuida de você?",
                     "O que você faria se se perdesse no mercado?"],
    },
    "dudu_04_e_as_ferramentas": {
        "pergunta": "Seu filho mexe em tudo que não pode?",
        "recado": "O Dudu pegou o martelo do pai escondido. Depois da leitura, mostre em casa o que ele só pode mexer junto com você.",
        "conversa": ["Por que o Dudu não podia pegar o martelo?",
                     "Do que ele estava brincando no jardim?",
                     "O que você queria consertar junto comigo?"],
    },
    "dudu_05_e_o_dia_chuvoso": {
        "pergunta": "Chuva, férias e criança entediada?",
        "recado": "O pai do Dudu abriu uma mala de brinquedos antigos. Leia e depois ensine ao seu filho uma brincadeira do seu tempo.",
        "conversa": ["Qual brinquedo da mala você queria experimentar?",
                     "Do que você acha que eu brincava quando era criança?",
                     "O que dá para fazer em casa quando falta luz?"],
    },
    "dudu_06_vai_ao_medico": {
        "pergunta": "Seu filho tem medo de médico?",
        "recado": "O Dudu tem certeza de que o médico é um monstro de jaleco. Leia uns dias antes da consulta e converse sobre como vai ser.",
        "conversa": ["Por que o Dudu achava que o médico era um monstro?",
                     "Qual plano de fuga dele foi o mais engraçado?",
                     "O que te deixa com medo no médico?"],
    },
    # ----------------------------------------------------------- BEBÊ LUCA
    "bebe_luca_zumbi_do_bem_01": {
        "pergunta": "Seu filho gosta de super-herói?",
        "recado": "Aqui o herói é um bebê zumbi que move as coisas com a mente. Capriche no “Zoooommmm!” e deixe ele esticar o braço junto.",
        "conversa": ["Se você movesse as coisas com a mente, o que faria primeiro?",
                     "O que deu errado quando o Bebê Luca levantou a menina do mar?",
                     "Você já ajudou alguém? Como foi?"],
    },
    "bebe_luca_zumbi_do_bem_02_no_parquinho": {
        "pergunta": "Seu filho vive dizendo que não tem nada para fazer?",
        "recado": "O Bebê Luca também, mesmo com brinquedo novo. Leia num dia de tédio e depois vão juntos ao parquinho.",
        "conversa": ["O que você gosta de fazer quando está entediado?",
                     "Qual é o melhor brinquedo do parquinho?",
                     "Você desceria aquela rampa de skate?"],
    },
    "bebe_luca_zumbi_do_bem_03_e_o_gigante_arruaceiro": {
        "pergunta": "Seu filho diz que é pequeno demais?",
        "recado": "Nesta história, quem enfrenta o gigante é um bebê. Boa para o dia em que ele disser “eu não consigo”.",
        "conversa": ["O que um pequeno consegue fazer que um grande não consegue?",
                     "Por que você acha que o gigante estava tão bravo?",
                     "Que poder você usaria contra um gigante?"],
    },
    "bebe_luca_zumbi_do_bem_04_vai_acampar": {
        "pergunta": "Vai acampar com as crianças?",
        "recado": "Leia antes da viagem. Ou na sala mesmo, com uma barraca de lençol e sem nenhum mosquito.",
        "conversa": ["Qual foi a pior parte do acampamento?",
                     "O que você levaria na mochila para acampar?",
                     "Você prefere dormir na barraca ou ver filme no sofá?"],
    },
    "bebe_luca_zumbi_do_bem_05_chale_campo": {
        "pergunta": "Seu filho gosta de levar um sustinho?",
        "recado": "Tem trovão, uivo e casa velha, mas quem mais se assusta é o pai. Se ele for pequeno ou medroso, leia de dia.",
        "conversa": ["O que você faria se ouvisse um uivo de noite?",
                     "Quem teve mais medo, o pai ou o Bebê Luca?",
                     "O que te ajuda quando você está com medo?"],
    },
    "bebe_luca_zumbi_do_bem_06_festival_rock": {
        "pergunta": "Seu filho ama música?",
        "recado": "Ponha para tocar uma música de que ele gosta e depois leia. No fim, inventem juntos uma letra bem maluca.",
        "conversa": ["Quem você queria ver cantando de pertinho?",
                     "Que nome teria a sua banda?",
                     "Em qual brinquedo do festival você iria primeiro?"],
    },
    # ------------------------------------------------------------ FERNANDO
    "fernando_o_lobisomem_vegano_01": {
        "pergunta": "Seu filho adora bichos?",
        "recado": "O Fernando também, e os três amigos dele estão com muita fome. Faça uma voz para cada monstro. A do Hans é a mais fácil.",
        "conversa": ["O que você faria se encontrasse um bicho machucado?",
                     "Com qual dos quatro amigos você se parece?",
                     "Você provaria um sorvete de beterraba?"],
    },
    "fernando_o_lobisomem_vegano_02_e_o_plano_do_bem": {
        "pergunta": "Quer ensinar seu filho a ajudar os outros?",
        "recado": "Comece pela história. Depois separem juntos um brinquedo ou uma roupa para doar.",
        "conversa": ["Por que o Fernando inventou uma desculpa para chamar os amigos?",
                     "Você acha que ele fez certo?",
                     "O que a gente poderia doar?"],
    },
    "fernando_o_lobisomem_vegano_03_e_o_fast_food": {
        "pergunta": "Seu filho pergunta de onde vem a comida?",
        "recado": "O Fernando não come carne. Os amigos só querem um hambúrguer. Rende conversa em qualquer casa, com ou sem carne no prato.",
        "conversa": ["Qual plaquinha foi a mais engraçada?",
                     "Dá para ser amigo de quem pensa diferente?",
                     "O que você escreveria na sua plaquinha?"],
    },
    "fernando_o_lobisomem_vegano_04_e_o_desafio": {
        "pergunta": "Seu filho não gosta de perder?",
        "recado": "Nesta corrida, tem gente que apronta para ganhar. Boa para ler antes de um jogo em família.",
        "conversa": ["As armadilhas foram justas?",
                     "Quem você achou que ia ganhar?",
                     "Se você ganhasse, aonde levaria os amigos?"],
    },
    "fernando_o_lobisomem_vegano_05_e_o_resgate": {
        "pergunta": "Seu filho está pedindo um bichinho?",
        "recado": "Leia antes de decidir. A história fala de abandono e de adoção, e ajuda a conversar sobre cuidar de um bicho todo dia.",
        "conversa": ["Por que os amigos ficaram na esquina com cartazes?",
                     "Do que um gato precisa para viver bem?",
                     "Que nome você daria para um gato?"],
    },
    # ------------------------------------------------------- HOMEM CATENGA
    "homem_catenga_01": {
        "pergunta": "Seu filho já conhece um herói do agreste?",
        "recado": "Este não tem capa nem mora em cidade grande. Nasceu na roça e tem uma cauda poderosa. Capriche no “Oxe!”",
        "conversa": ["O que você faria com uma cauda tão forte?",
                     "Por que o vilão trouxe os gafanhotos?",
                     "Que bicho te daria o melhor superpoder?"],
    },
    "homem_catenga_02_vespatron": {
        "pergunta": "Seu filho gosta de vilão atrapalhado?",
        "recado": "O VespaTRON quer meter medo, mas o Homem Catenga ri do nome dele. Leia o vilão com voz bem brava e tente não rir.",
        "conversa": ["Como o Homem Catenga enganou o VespaTRON?",
                     "Que nome de vilão você inventaria?",
                     "Você já riu numa hora em que não podia?"],
    },
    "homem_catenga_03_escorpeao": {
        "pergunta": "Seu filho já ganhou um apelido de que não gostou?",
        "recado": "O vilão desta história era um homem que ninguém chamava pelo nome. É a mais séria do Homem Catenga: leia junto e sem pressa.",
        "conversa": ["Como o José Bonifácio se sentia quando riam dele?",
                     "Algum apelido já te deixou triste?",
                     "O que a gente pode fazer quando vê alguém sendo maltratado?"],
    },
    # --------------------------------------------------------------- VELOZ
    "veloz_a_tartaruga_ligeira_01": {
        "pergunta": "Criança acelerada na hora de dormir?",
        "recado": "A Veloz fala de-va-gar. Leia no ritmo dela e vá baixando a voz até o fim.",
        "conversa": ["Por que o coelho bateu a cabeça?",
                     "O que você gosta de fazer bem devagar?",
                     "Consegue falar igual à Veloz?"],
    },
    "veloz_a_tartaruga_ligeira_02_e_a_raposa": {
        "pergunta": "Seu filho está aprendendo a fazer amigos?",
        "recado": "Aqui a amizade começa com uma raposa querendo almoçar a tartaruga. Boa para conversar sobre raiva e gentileza.",
        "conversa": ["Como a Veloz se protegeu?",
                     "Por que a raposa estava tão brava?",
                     "Você já ficou amigo de alguém que parecia chato?"],
    },
    "veloz_a_tartaruga_ligeira_03_e_o_bolo_furtado": {
        "pergunta": "Seu filho pegou alguma coisa sem pedir?",
        "recado": "Alguém também pegou o bolo do João, o Jacaré. A história ajuda a falar de pedir desculpas sem precisar de bronca.",
        "conversa": ["Por que levaram o bolo do João?",
                     "O que você diria para ele?",
                     "Você provaria um bolo de chocolate com pepino?"],
    },
    "veloz_a_tartaruga_ligeira_04_e_o_salvamento": {
        "pergunta": "Seu filho gosta de ajudar?",
        "recado": "Um cachorro caiu no rio, e a mais devagar da floresta precisa correr. Boa para mostrar que em dois fica mais fácil.",
        "conversa": ["Como a Veloz e o Hoppinho ajudaram o cachorro?",
                     "Se alguém estivesse em perigo na água, quem você chamaria?",
                     "Quem já te ajudou quando você precisou?"],
    },
    "veloz_a_tartaruga_ligeira_05_e_a_caixa_magica": {
        "pergunta": "Seu filho não larga o celular?",
        "recado": "A Veloz e a Box também se encantam com uma caixa que cai do céu. Leia e deixe ele adivinhar o que era.",
        "conversa": ["O que era a caixa mágica?",
                     "Que careta você faria para ela?",
                     "Do que você mais gosta de brincar longe da tela?"],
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
