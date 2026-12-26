# -*- coding: utf-8 -*-
# =============================================================================
# gerar_baixar.py — SameSTORY · a página samestoryapp.com/baixar (D-CAMP-2)
#
# O QUE ESTE SCRIPT FAZ (em palavras simples):
#   Cria o arquivo baixar/index.html, o endereço ÚNICO de todo anúncio,
#   criador e matéria:
#       samestoryapp.com/baixar?origem=<nome>&meio=<meio>
#   A página descobre em que aparelho a pessoa está:
#       Android ........ vai para a Google Play, levando o nome da origem;
#       iPhone e iPad .. "em breve" e lista de espera (ou, com a chave
#                        IOS_NO_AR ligada, vai para a App Store);
#       computador ..... mostra os botões e um QR deste mesmo endereço.
#
# COMO RODAR (no Terminal do Mac, dentro da pasta do site):
#   python3 gerar_baixar.py
#   Rode de novo sempre que mudar algo aqui.
#
# REGRAS:
#   · sem rastreador, sem cookie e sem nada carregado de outro site (nem a
#     fonte: a página usa a letra do próprio aparelho). A única coisa que SAI
#     daqui é a lista de espera, e só quando a pessoa aperta "Avise-me";
#   · sem preço e sem palavra de venda; texto para adulto;
#   · a origem vai SÓ em utm_source, utm_medium e utm_campaign. O utm_content
#     é das histórias e o utm_term é dos convites (D-LINK-11).
# =============================================================================

import json, re, sys, urllib.parse

# O que já existe no gerador da página principal vem de lá, sem copiar.
from gerar_home import (SITE, DOMINIO, EMAIL, LINK_PLAY, ORDEM, NOME_IDIOMA, CAMINHO,
                        ARQ, TEXTOS as TEXTOS_HOME, CHAVE_IDIOMA, e)

# =============================================================================
# AS CHAVES — no dia do iPhone, só estas três mudam (e roda-se o script)
#
#   IOS_NO_AR ................. False = o iPhone vê "em breve" e a lista de
#                               espera. True = o iPhone vai para a App Store.
#   ID_APP_STORE .............. só os números do app na App Store. No endereço
#                               apps.apple.com/app/id1234567890, é 1234567890.
#   CODIGO_PROVEDOR_APPLE ..... o número da nossa conta nos links de campanha
#                               da Apple (o "pt="). Vazio = o link funciona,
#                               mas a Apple não conta de onde a pessoa veio.
# =============================================================================
IOS_NO_AR = False
ID_APP_STORE = ''
CODIGO_PROVEDOR_APPLE = ''

# =============================================================================
# LISTA DE ESPERA — o formulário do Google que serve de caixa de entrada
# (D-CAMP-3)
#
#   A pessoa preenche o e-mail na NOSSA página, no idioma dela, e a página
#   envia para este formulário. Cada "entry.…" é o nome de uma pergunta lá
#   dentro.
#
#   ⚠️ NÃO mude o texto das opções no formulário do Google (os idiomas e a
#   frase do "sim"). Elas precisam ser iguais às daqui, letra por letra. Se
#   não forem, o Google recusa o envio e a página não tem como saber.
#
#   Para ver e editar o formulário:
#   https://docs.google.com/forms/d/15mRMml3JDI5OD8RjfUPVvFage_RO6LOQwZ_NtRefoOE/edit
# =============================================================================
FORMULARIO = dict(
    envio="https://docs.google.com/forms/d/e/1FAIpQLSdu07RmqKG7T7Fw3sEApzbZB8M3H4Xbvi6Bo8HuRor7go48Gg/formResponse",
    email="emailAddress",             # o e-mail que a pessoa digitou
    idioma="entry.1195332247",        # o idioma da página
    aceite="entry.1827638885",        # a caixa "tenho 18 anos ou mais e aceito"
    origem="entry.1677440736",        # de onde a pessoa veio (ex.: insta_bio)
    sim="I am an adult and I agree / Sou adulto e aceito",
)
# As opções de idioma que existem no formulário do Google.
IDIOMAS_DO_FORMULARIO = {"pt-BR", "pt-PT", "en", "es", "fr", "de", "it", "nl"}

# O nome da campanha no bilhete da Play (é o mesmo para todas as origens).
CAMPANHA = 'campanha_l'

# =============================================================================
# TEXTOS — os 8 idiomas
#   titulo/texto ............ computador (e quem está sem JavaScript)
#   and_titulo/and_texto .... Android, enquanto a Play abre
#   ios_titulo/ios_texto .... iPhone, antes de o app chegar lá
#   ap_titulo/ap_texto ...... iPhone, enquanto a App Store abre (chave ligada)
#   lista_* , avisar ........ a lista de espera (avisar = o botão)
#   rotulo/aceite ........... o campo do e-mail e a caixa de consentimento
#   sucesso/erro ............ o recado depois de apertar o botão
#   assunto/corpo ........... o e-mail já escrito (a reserva do formulário)
# =============================================================================
TEXTOS = {
 "pt": dict(
  titulo="Leve o SameSTORY para o seu celular", texto="Você lê em voz alta e a criança acompanha as ilustrações, no mesmo aparelho ou longe, no dela.",
  qr="Aponte a câmera do celular para o código.", qr_alt="Código QR com o endereço desta página",
  and_titulo="Abrindo o Google Play…", and_texto="Se ele não abrir sozinho, toque no botão.",
  ios_titulo="Chega ao iPhone em breve", ios_texto="Estamos preparando o SameSTORY para iPhone e iPad.",
  ap_titulo="Abrindo a App Store…", ap_texto="Se ela não abrir sozinha, toque no botão.",
  tenho_android="Tenho um Android em casa",
  lista_titulo="No iPhone, em breve", lista_texto="Mandamos um e-mail quando ele chegar ao iPhone e ao iPad.",
  avisar="Avise-me", consentimento="Só para adultos. Usamos seu e-mail apenas para esse aviso.",
  politica="Política de Privacidade", ou="Ou escreva para", site="Conhecer o SameSTORY",
  rotulo="Seu e-mail", aceite="Tenho 18 anos ou mais e aceito receber um e-mail quando o SameSTORY chegar ao iPhone e ao iPad.",
  sucesso="Tudo certo! Avisaremos você quando o SameSTORY chegar à App Store.",
  erro="Não foi possível enviar. Tente de novo ou escreva para contact@samestoryapp.com.",
  assunto="Avise-me quando o SameSTORY chegar ao iPhone",
  corpo="Quero receber um e-mail quando o SameSTORY chegar ao iPhone. Tenho 18 anos ou mais e autorizo o uso do meu e-mail só para esse aviso."),
 "pt_PT": dict(
  titulo="Leve o SameSTORY para o seu telemóvel", texto="O adulto lê em voz alta e a criança acompanha as ilustrações, no mesmo aparelho ou longe, no dela.",
  qr="Aponte a câmara do telemóvel para o código.", qr_alt="Código QR com o endereço desta página",
  and_titulo="A abrir o Google Play…", and_texto="Se não abrir sozinho, toque no botão.",
  ios_titulo="Chega ao iPhone em breve", ios_texto="Estamos a preparar o SameSTORY para iPhone e iPad.",
  ap_titulo="A abrir a App Store…", ap_texto="Se não abrir sozinha, toque no botão.",
  tenho_android="Tenho um Android em casa",
  lista_titulo="No iPhone, em breve", lista_texto="Enviamos um e-mail quando chegar ao iPhone e ao iPad.",
  avisar="Avisem-me", consentimento="Só para adultos. Usamos o seu e-mail apenas para este aviso.",
  politica="Política de Privacidade", ou="Ou escreva para", site="Conhecer o SameSTORY",
  rotulo="O seu e-mail", aceite="Tenho 18 anos ou mais e aceito receber um e-mail quando o SameSTORY chegar ao iPhone e ao iPad.",
  sucesso="Tudo certo! Avisaremos quando o SameSTORY chegar à App Store.",
  erro="Não foi possível enviar. Tente novamente ou escreva para contact@samestoryapp.com.",
  assunto="Avisem-me quando o SameSTORY chegar ao iPhone",
  corpo="Quero receber um e-mail quando o SameSTORY chegar ao iPhone. Tenho 18 anos ou mais e autorizo o uso do meu e-mail apenas para este aviso."),
 "en": dict(
  titulo="Get SameSTORY on your phone", texto="You read aloud and your child follows the illustrations, on the same device or far away on their own.",
  qr="Point your phone's camera at the code.", qr_alt="QR code with the address of this page",
  and_titulo="Opening Google Play…", and_texto="If it doesn't open by itself, tap the button.",
  ios_titulo="Coming soon to iPhone", ios_texto="We are getting SameSTORY ready for iPhone and iPad.",
  ap_titulo="Opening the App Store…", ap_texto="If it doesn't open by itself, tap the button.",
  tenho_android="I have an Android at home",
  lista_titulo="Coming soon to iPhone", lista_texto="We'll send you an email when it arrives on iPhone and iPad.",
  avisar="Notify me", consentimento="Adults only. We use your email for this notice and nothing else.",
  politica="Privacy Policy", ou="Or write to", site="About SameSTORY",
  rotulo="Your email", aceite="I am 18 or older and agree to receive one email when SameSTORY arrives on iPhone and iPad.",
  sucesso="You're on the list! We'll email you when SameSTORY is on the App Store.",
  erro="We couldn't send it. Try again or write to contact@samestoryapp.com.",
  assunto="Notify me when SameSTORY comes to iPhone",
  corpo="I would like to receive an email when SameSTORY comes to iPhone. I am 18 or older and I agree to my email being used for this notice only."),
 "es": dict(
  titulo="Lleva SameSTORY a tu móvil", texto="Tú lees en voz alta y el niño sigue las ilustraciones, en el mismo dispositivo o lejos, en el suyo.",
  qr="Apunta con la cámara del móvil al código.", qr_alt="Código QR con la dirección de esta página",
  and_titulo="Abriendo Google Play…", and_texto="Si no se abre solo, toca el botón.",
  ios_titulo="Muy pronto en iPhone", ios_texto="Estamos preparando SameSTORY para iPhone y iPad.",
  ap_titulo="Abriendo el App Store…", ap_texto="Si no se abre solo, toca el botón.",
  tenho_android="Tengo un Android en casa",
  lista_titulo="Muy pronto en iPhone", lista_texto="Te enviaremos un correo cuando llegue a iPhone y iPad.",
  avisar="Avísame", consentimento="Solo para adultos. Usamos tu correo únicamente para este aviso.",
  politica="Política de Privacidad", ou="O escribe a", site="Conocer SameSTORY",
  rotulo="Tu correo electrónico", aceite="Tengo 18 años o más y acepto recibir un correo cuando SameSTORY llegue al iPhone y al iPad.",
  sucesso="¡Listo! Te avisaremos cuando SameSTORY llegue a la App Store.",
  erro="No se pudo enviar. Inténtalo de nuevo o escribe a contact@samestoryapp.com.",
  assunto="Avísenme cuando SameSTORY llegue a iPhone",
  corpo="Quiero recibir un correo cuando SameSTORY llegue a iPhone. Tengo 18 años o más y autorizo el uso de mi correo solo para este aviso."),
 "it": dict(
  titulo="Porta SameSTORY sul tuo telefono", texto="Tu leggi ad alta voce e il bambino segue le illustrazioni, sullo stesso dispositivo o lontano, sul suo.",
  qr="Inquadra il codice con la fotocamera del telefono.", qr_alt="Codice QR con l'indirizzo di questa pagina",
  and_titulo="Apertura di Google Play…", and_texto="Se non si apre da solo, tocca il pulsante.",
  ios_titulo="Presto su iPhone", ios_texto="Stiamo preparando SameSTORY per iPhone e iPad.",
  ap_titulo="Apertura dell'App Store…", ap_texto="Se non si apre da solo, tocca il pulsante.",
  tenho_android="Ho un Android a casa",
  lista_titulo="Presto su iPhone", lista_texto="Ti mandiamo un'e-mail quando arriva su iPhone e iPad.",
  avisar="Avvisami", consentimento="Solo per adulti. Usiamo la tua e-mail soltanto per questo avviso.",
  politica="Informativa sulla privacy", ou="Oppure scrivi a", site="Scopri SameSTORY",
  rotulo="La tua email", aceite="Ho almeno 18 anni e accetto di ricevere un'email quando SameSTORY arriverà su iPhone e iPad.",
  sucesso="Fatto! Ti avviseremo quando SameSTORY sarà sull'App Store.",
  erro="Invio non riuscito. Riprova o scrivi a contact@samestoryapp.com.",
  assunto="Avvisatemi quando SameSTORY arriva su iPhone",
  corpo="Vorrei ricevere un'e-mail quando SameSTORY arriva su iPhone. Ho almeno 18 anni e acconsento all'uso della mia e-mail solo per questo avviso."),
 "de": dict(
  titulo="SameSTORY auf Ihr Handy holen", texto="Sie lesen vor, und das Kind folgt den Bildern: auf demselben Gerät oder weit weg auf dem eigenen.",
  qr="Richten Sie die Handykamera auf den Code.", qr_alt="QR-Code mit der Adresse dieser Seite",
  and_titulo="Google Play wird geöffnet…", and_texto="Falls es sich nicht von selbst öffnet, tippen Sie auf die Schaltfläche.",
  ios_titulo="Bald auf dem iPhone", ios_texto="Wir bereiten SameSTORY für iPhone und iPad vor.",
  ap_titulo="Der App Store wird geöffnet…", ap_texto="Falls er sich nicht von selbst öffnet, tippen Sie auf die Schaltfläche.",
  tenho_android="Ich habe ein Android-Gerät zu Hause",
  lista_titulo="Bald auf dem iPhone", lista_texto="Wir schreiben Ihnen eine E-Mail, sobald es für iPhone und iPad da ist.",
  avisar="Benachrichtigen", consentimento="Nur für Erwachsene. Wir nutzen Ihre E-Mail-Adresse ausschließlich für diese Nachricht.",
  politica="Datenschutzerklärung", ou="Oder schreiben Sie an", site="SameSTORY kennenlernen",
  rotulo="Ihre E-Mail-Adresse", aceite="Ich bin mindestens 18 Jahre alt und möchte eine E-Mail erhalten, sobald SameSTORY für iPhone und iPad verfügbar ist.",
  sucesso="Alles klar! Wir melden uns, sobald SameSTORY im App Store ist.",
  erro="Senden fehlgeschlagen. Versuchen Sie es erneut oder schreiben Sie an contact@samestoryapp.com.",
  assunto="Benachrichtigung: SameSTORY auf dem iPhone",
  corpo="Ich möchte eine E-Mail erhalten, sobald SameSTORY auf dem iPhone verfügbar ist. Ich bin mindestens 18 Jahre alt und willige ein, dass meine E-Mail-Adresse nur für diese Nachricht verwendet wird."),
 "fr": dict(
  titulo="SameSTORY sur votre téléphone", texto="Vous lisez à voix haute et l'enfant suit les illustrations, sur le même appareil ou au loin, sur le sien.",
  qr="Visez le code avec l'appareil photo du téléphone.", qr_alt="Code QR avec l'adresse de cette page",
  and_titulo="Ouverture de Google Play…", and_texto="S'il ne s'ouvre pas tout seul, touchez le bouton.",
  ios_titulo="Bientôt sur iPhone", ios_texto="Nous préparons SameSTORY pour iPhone et iPad.",
  ap_titulo="Ouverture de l'App Store…", ap_texto="S'il ne s'ouvre pas tout seul, touchez le bouton.",
  tenho_android="J'ai un Android à la maison",
  lista_titulo="Bientôt sur iPhone", lista_texto="Nous vous enverrons un e-mail à son arrivée sur iPhone et iPad.",
  avisar="Me prévenir", consentimento="Réservé aux adultes. Votre e-mail sert uniquement à cet avis.",
  politica="Politique de confidentialité", ou="Ou écrivez à", site="Découvrir SameSTORY",
  rotulo="Votre e-mail", aceite="J'ai 18 ans ou plus et j'accepte de recevoir un e-mail lorsque SameSTORY arrivera sur iPhone et iPad.",
  sucesso="C'est noté ! Nous vous préviendrons lorsque SameSTORY sera sur l'App Store.",
  erro="L'envoi a échoué. Réessayez ou écrivez à contact@samestoryapp.com.",
  assunto="Prévenez-moi quand SameSTORY arrive sur iPhone",
  corpo="Je souhaite recevoir un e-mail quand SameSTORY arrivera sur iPhone. J'ai 18 ans ou plus et j'accepte que mon e-mail serve uniquement à cet avis."),
 "nl": dict(
  titulo="Zet SameSTORY op je telefoon", texto="Jij leest voor en je kind volgt de illustraties, op hetzelfde apparaat of ver weg op het eigen apparaat.",
  qr="Richt de camera van je telefoon op de code.", qr_alt="QR-code met het adres van deze pagina",
  and_titulo="Google Play wordt geopend…", and_texto="Gaat het niet vanzelf open? Tik op de knop.",
  ios_titulo="Binnenkort op iPhone", ios_texto="We maken SameSTORY klaar voor iPhone en iPad.",
  ap_titulo="De App Store wordt geopend…", ap_texto="Gaat het niet vanzelf open? Tik op de knop.",
  tenho_android="Ik heb thuis een Android",
  lista_titulo="Binnenkort op iPhone", lista_texto="We sturen je een e-mail zodra het er is voor iPhone en iPad.",
  avisar="Houd me op de hoogte", consentimento="Alleen voor volwassenen. We gebruiken je e-mailadres uitsluitend voor dit bericht.",
  politica="Privacybeleid", ou="Of mail naar", site="Meer over SameSTORY",
  rotulo="Je e-mailadres", aceite="Ik ben 18 jaar of ouder en wil één e-mail ontvangen zodra SameSTORY beschikbaar is voor iPhone en iPad.",
  sucesso="Gelukt! We mailen je zodra SameSTORY in de App Store staat.",
  erro="Verzenden is niet gelukt. Probeer het opnieuw of mail naar contact@samestoryapp.com.",
  assunto="Laat me weten wanneer SameSTORY op iPhone komt",
  corpo="Ik wil graag een e-mail ontvangen wanneer SameSTORY op iPhone komt. Ik ben 18 jaar of ouder en ga ermee akkoord dat mijn e-mailadres alleen voor dit bericht wordt gebruikt."),
}


def link_de_reserva(cod):
    """A reserva do formulário: um e-mail já escrito, com o pedido e a
    autorização no idioma da pessoa."""
    T = TEXTOS[cod]
    corpo = f'{T["corpo"]}\n\n({NOME_IDIOMA[cod]})'
    return "mailto:%s?subject=%s&body=%s" % (EMAIL, urllib.parse.quote(T["assunto"]), urllib.parse.quote(corpo))


# =============================================================================
# O SCRIPT DA PÁGINA
# A primeira parte (entre "funcoes:inicio" e "funcoes:fim") só faz contas e
# não mexe na tela. Por isso dá para testá-la fora do navegador.
# =============================================================================
SCRIPT = r"""
/* funcoes:inicio */
// Lê um parâmetro do endereço. Se não existir, devolve texto vazio.
function lerParametro(busca, nome) {
  try { return new URLSearchParams(busca).get(nome) || ''; } catch (erro) { return ''; }
}
// Origem: letras minúsculas, números, _ e -, até 36 (o limite do app).
// Qualquer outra coisa vira "site". Maiúscula digitada sem querer é aceita.
function limparOrigem(valor) {
  valor = String(valor || '').toLowerCase();
  return /^[a-z0-9_-]{1,36}$/.test(valor) ? valor : 'site';
}
// Meio: só estes quatro. Qualquer outra coisa vira "social".
function limparMeio(valor) {
  valor = String(valor || '').toLowerCase();
  return ['pago', 'criador', 'imprensa', 'social'].indexOf(valor) >= 0 ? valor : 'social';
}
// O endereço da Play com o "bilhete": é ele que conta ao app de onde a
// pessoa veio, depois de instalado.
function linkDaPlay(origem, meio) {
  var bilhete = 'utm_source=' + origem + '&utm_medium=' + meio + '&utm_campaign=' + CONFIG.campanha;
  return CONFIG.play + '&referrer=' + encodeURIComponent(bilhete);
}
// O endereço da App Store. Só leva a origem se tivermos o código da nossa
// conta na Apple (sem ele, a Apple ignora). Lá o nome vai até 30 letras.
function linkDaApple(origem) {
  var base = 'https://apps.apple.com/app/apple-store/id' + CONFIG.idApple;
  if (!CONFIG.provedor) return base;
  return base + '?pt=' + CONFIG.provedor + '&ct=' + origem.slice(0, 30) + '&mt=8';
}
// Que aparelho é este? O iPad se apresenta como Mac, mas Mac não tem tela de
// toque: Mac com mais de um ponto de toque é iPad.
function qualAparelho(agente, toques) {
  if (/iPhone|iPad|iPod/i.test(agente) && !/Windows Phone/i.test(agente)) return 'iphone';
  if (/Macintosh/i.test(agente) && toques > 1) return 'iphone';
  if (/Android/i.test(agente) && !/Windows Phone/i.test(agente)) return 'android';
  return 'computador';
}
// Robôs de busca e de prévia não são levados à loja. (Cubot é marca de celular.)
function ehRobo(agente) {
  return /bot|crawl|spider|slurp|preview|lighthouse|facebookexternalhit|google-inspectiontool|googleother/i
    .test(String(agente).replace(/cubot/ig, ''));
}
// O idioma: a escolha já feita no site; senão, o primeiro do navegador que
// temos; senão, inglês. Só "pt-PT" é Portugal; outro português é do Brasil.
function escolherIdioma(guardado, lista) {
  if (Object.prototype.hasOwnProperty.call(TEXTOS, guardado)) return guardado;
  for (var i = 0; i < lista.length; i++) {
    var partes = String(lista[i]).toLowerCase().replace(/_/g, '-').split('-');
    var cod = partes[0] === 'pt' ? (partes.length > 1 && partes[partes.length - 1] === 'pt' ? 'pt_PT' : 'pt') : partes[0];
    if (Object.prototype.hasOwnProperty.call(TEXTOS, cod)) return cod;
  }
  return 'en';
}
// O endereço que vai no QR: esta mesma página, com a mesma origem e o mesmo meio.
function enderecoDoQr(origem, meio) {
  return CONFIG.pagina + '?origem=' + origem + '&meio=' + meio;
}

// ---- Desenhista de QR (feito para esta página; segue a norma ISO 18004) ----
// Recebe um texto simples de até 106 letras e devolve uma grade de quadradinhos
// (1 = preto, 0 = branco). Correção de erro nível M: lê mesmo com 15% sujo.
function gerarQr(texto) {
  // Por tamanho do QR (1 a 6): blocos, letras por bloco, letras de correção
  // por bloco e o centro do quadradinho de alinhamento.
  var TABELA = [null, [1, 16, 10, 0], [1, 28, 16, 18], [1, 44, 26, 22], [2, 32, 18, 26], [2, 43, 24, 30], [4, 27, 16, 34]];
  var v, t, i, j, k, l, c;
  for (v = 1; v <= 6; v++) { t = TABELA[v]; if (texto.length + 2 <= t[0] * t[1]) break; }
  if (v > 6) return null;                                   // comprido demais: sem QR
  var blocos = t[0], porBloco = t[1], correcao = t[2], total = blocos * porBloco, lado = 17 + 4 * v;

  // 1) O texto vira uma fila de zeros e uns, completada até encher o QR.
  var bits = [];
  function por(valor, quantos) { for (var b = quantos - 1; b >= 0; b--) bits.push((valor >> b) & 1); }
  por(4, 4); por(texto.length, 8);
  for (i = 0; i < texto.length; i++) por(texto.charCodeAt(i) & 255, 8);
  por(0, 4);
  while (bits.length % 8) bits.push(0);
  for (i = 0; bits.length < total * 8; i++) por(i % 2 ? 17 : 236, 8);
  var dados = [];
  for (i = 0; i < total; i++) { c = 0; for (j = 0; j < 8; j++) c = c * 2 + bits[i * 8 + j]; dados.push(c); }

  // 2) As letras de correção de erro (a conta de Reed-Solomon).
  var EXP = [], LOG = [], x = 1;
  for (i = 0; i < 255; i++) { EXP[i] = x; LOG[x] = i; x <<= 1; if (x > 255) x ^= 285; }
  function vezes(a, b) { return a && b ? EXP[(LOG[a] + LOG[b]) % 255] : 0; }
  var g = [1];
  for (i = 0; i < correcao; i++) {
    var novo = g.concat([0]);
    for (j = 0; j < g.length; j++) novo[j + 1] ^= vezes(g[j], EXP[i]);
    g = novo;
  }
  var partesDados = [], partesCorrecao = [];
  for (k = 0; k < blocos; k++) {
    var parte = dados.slice(k * porBloco, (k + 1) * porBloco), resto = parte.slice();
    for (i = 0; i < correcao; i++) resto.push(0);
    for (i = 0; i < porBloco; i++) {
      var f = resto[i];
      for (j = 0; j < g.length; j++) resto[i + j] ^= vezes(g[j], f);
    }
    partesDados.push(parte); partesCorrecao.push(resto.slice(porBloco));
  }
  var fila = [];                                            // os blocos vão intercalados
  for (i = 0; i < porBloco; i++) for (k = 0; k < blocos; k++) fila.push(partesDados[k][i]);
  for (i = 0; i < correcao; i++) for (k = 0; k < blocos; k++) fila.push(partesCorrecao[k][i]);

  // 3) As partes fixas do desenho: os 3 olhos, o alinhamento e as réguas.
  var grade = [], fixo = [];
  for (l = 0; l < lado; l++) { grade.push([]); fixo.push([]); for (c = 0; c < lado; c++) { grade[l].push(0); fixo[l].push(0); } }
  function marca(li, co, preto) { if (li >= 0 && co >= 0 && li < lado && co < lado) { grade[li][co] = preto ? 1 : 0; fixo[li][co] = 1; } }
  function quadro(li, co, raio) {
    for (var a = -raio; a <= raio; a++) for (var b = -raio; b <= raio; b++) {
      var d = Math.max(Math.abs(a), Math.abs(b));
      marca(li + a, co + b, raio === 4 ? (d !== 2 && d !== 4) : d !== 1);
    }
  }
  for (i = 0; i < lado; i++) { marca(6, i, i % 2 === 0); marca(i, 6, i % 2 === 0); }
  quadro(3, 3, 4); quadro(3, lado - 4, 4); quadro(lado - 4, 3, 4);
  if (t[3]) quadro(t[3], t[3], 2);
  function formato(mascara) {                               // diz ao leitor o nível e a máscara
    var valor = mascara, r = valor << 10;                   // nível M = 00
    for (var b = 14; b >= 10; b--) if ((r >> b) & 1) r ^= 1335 << (b - 10);
    var codigo = ((valor << 10) | r) ^ 21522;
    for (b = 0; b < 15; b++) {
      var bit = (codigo >> b) & 1;
      if (b < 6) marca(b, 8, bit); else if (b < 8) marca(b + 1, 8, bit);
      else if (b === 8) marca(8, 7, bit); else marca(8, 14 - b, bit);
      if (b < 8) marca(8, lado - 1 - b, bit); else marca(lado - 15 + b, 8, bit);
    }
    marca(lado - 8, 8, 1);
  }
  formato(0);

  // 4) Os dados entram em zigue-zague, de baixo para cima, da direita para a esquerda.
  var n = 0, sobe = true;
  for (c = lado - 1; c > 0; c -= 2) {
    if (c === 6) c = 5;                                     // pula a régua vertical
    for (i = 0; i < lado; i++) {
      l = sobe ? lado - 1 - i : i;
      for (j = 0; j < 2; j++) if (!fixo[l][c - j]) {
        grade[l][c - j] = n < fila.length * 8 ? (fila[n >> 3] >> (7 - n % 8)) & 1 : 0;
        n++;
      }
    }
    sobe = !sobe;
  }

  // 5) Máscara: 8 jeitos de embaralhar; fica o mais fácil de ler pela câmera.
  var MASCARAS = [
    function (a, b) { return (a + b) % 2; }, function (a) { return a % 2; },
    function (a, b) { return b % 3; }, function (a, b) { return (a + b) % 3; },
    function (a, b) { return (Math.floor(a / 2) + Math.floor(b / 3)) % 2; },
    function (a, b) { return a * b % 2 + a * b % 3; },
    function (a, b) { return (a * b % 2 + a * b % 3) % 2; },
    function (a, b) { return ((a + b) % 2 + a * b % 3) % 2; }];
  function aplicar(m) { for (var a = 0; a < lado; a++) for (var b = 0; b < lado; b++) if (!fixo[a][b] && !MASCARAS[m](a, b)) grade[a][b] ^= 1; }
  function nota() {                                         // quanto maior, pior de ler
    var soma = 0, pretos = 0, a, b;
    for (var sentido = 0; sentido < 2; sentido++) for (a = 0; a < lado; a++) {
      var linha = '';
      for (b = 0; b < lado; b++) linha += sentido ? grade[b][a] : grade[a][b];
      (linha.match(/0{5,}|1{5,}/g) || []).forEach(function (s) { soma += s.length - 2; });
      for (b = 0; b + 11 <= lado; b++) { var s = linha.substr(b, 11); if (s === '10111010000' || s === '00001011101') soma += 40; }
      if (!sentido) pretos += linha.split('1').length - 1;
    }
    for (a = 0; a < lado - 1; a++) for (b = 0; b < lado - 1; b++)
      if (grade[a][b] === grade[a + 1][b] && grade[a][b] === grade[a][b + 1] && grade[a][b] === grade[a + 1][b + 1]) soma += 3;
    return soma + Math.floor(Math.abs(pretos * 20 / (lado * lado) - 10)) * 10;
  }
  var melhor = 0, menor = Infinity;
  for (i = 0; i < 8; i++) {
    aplicar(i); formato(i);
    var agora = nota();
    if (agora < menor) { menor = agora; melhor = i; }
    aplicar(i);                                             // aplicar de novo desfaz
  }
  aplicar(melhor); formato(melhor);
  return grade;
}
/* funcoes:fim */

// ---- Daqui para baixo, o que acontece na tela ----
(function () {
  function peca(id) { return document.getElementById(id); }
  var agente = navigator.userAgent || '';
  var origem = limparOrigem(lerParametro(location.search, 'origem'));
  var meio = limparMeio(lerParametro(location.search, 'meio'));
  var aparelho = qualAparelho(agente, navigator.maxTouchPoints || 0);
  // Quem toca em "Avise-me" na página principal chega com #iphone no endereço:
  // quer a lista de espera, mesmo que esteja num Android. Não vai para a Play.
  if (!CONFIG.iosNoAr && location.hash === '#iphone') aparelho = 'iphone';

  // 1) O idioma. Só LÊ a escolha já feita no site; não guarda nada.
  var guardado = null;
  try { guardado = localStorage.getItem(CONFIG.gaveta); } catch (erro) {}
  var cod = escolherIdioma(guardado, navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || '']);
  var T = TEXTOS[cod];
  document.documentElement.lang = T.lang;
  var itens = document.querySelectorAll('[data-t]');
  for (var i = 0; i < itens.length; i++) itens[i].textContent = T[itens[i].getAttribute('data-t')];
  peca('politica').href = T.link_politica;
  peca('site').href = T.link_site;
  if (peca('reserva-email')) peca('reserva-email').href = T.link_reserva;

  // 2) Os botões das lojas ganham a origem.
  var play = linkDaPlay(origem, meio);
  peca('play').href = play;
  if (CONFIG.iosNoAr) peca('apple').href = linkDaApple(origem);

  // 3) A tela de cada aparelho.
  if (aparelho === 'android') {
    peca('titulo').textContent = T.and_titulo; peca('texto').textContent = T.and_texto;
    peca('iphone').hidden = true;
  } else if (aparelho === 'iphone') {
    peca('titulo').textContent = CONFIG.iosNoAr ? T.ap_titulo : T.ios_titulo;
    peca('texto').textContent = CONFIG.iosNoAr ? T.ap_texto : T.ios_texto;
    peca('play').textContent = T.tenho_android;
    peca('play').className = 'botao botao-secundario';
    peca('botoes').insertBefore(peca('iphone'), peca('play'));   // o do iPhone vem primeiro
    if (peca('lista-titulo')) peca('lista-titulo').hidden = true;  // já está no título de cima
  } else {
    var grade = gerarQr(enderecoDoQr(origem, meio));
    if (grade) {
      var lado = grade.length + 8, desenho = '';                // 4 quadradinhos de margem
      for (var l = 0; l < grade.length; l++) for (var c = 0; c < grade.length; c++)
        if (grade[l][c]) desenho += 'M' + (c + 4) + ' ' + (l + 4) + 'h1v1h-1z';
      peca('qr-svg').setAttribute('viewBox', '0 0 ' + lado + ' ' + lado);
      peca('qr-svg').setAttribute('aria-label', T.qr_alt);
      peca('qr-tracos').setAttribute('d', desenho);
      peca('qr').hidden = false;
    }
  }
  document.title = peca('titulo').textContent + ' | SameSTORY';
  if (peca('lista-iphone')) prepararLista();

  // A lista de espera (D-CAMP-3): envia o e-mail sem sair da página.
  function prepararLista() {
    var lista = peca('lista-iphone'), aviso = peca('lista-aviso'), botao = peca('avisar');
    // O que a pessoa não precisa ver: o idioma da página e de onde ela veio.
    peca('lista-idioma').value = T.lang;
    peca('lista-origem').value = origem;
    lista.addEventListener('submit', function (evento) {
      // Navegador antigo demais: deixa o envio comum, que abre a página do Google.
      if (!window.fetch || !window.URLSearchParams) return;
      evento.preventDefault();                // não troca de página
      if (botao.disabled) return;             // já está enviando
      botao.disabled = true;                  // evita o clique duplo
      aviso.textContent = '';
      // "no-cors": o navegador envia, mas não deixa ler a resposta do Google.
      // Aqui só sabemos se a internet falhou, não se o Google recusou.
      // "omit": não manda junto nenhum cookie do Google.
      fetch(lista.action, {
        method: 'POST', mode: 'no-cors', credentials: 'omit',
        body: new URLSearchParams(new FormData(lista))
      }).then(function () {
        lista.reset();                        // apaga o e-mail da tela
        lista.hidden = true;                  // o recado entra no lugar do formulário
        peca('reserva').hidden = true;
        aviso.textContent = T.sucesso;
        aviso.focus();                        // o leitor de tela continua daqui
      }).catch(function () {                  // sem internet: mostra a reserva
        aviso.textContent = T.erro;
        botao.disabled = false;               // deixa tentar de novo
      });
    });
  }

  // 4) Direto para a loja. "replace" = o botão Voltar não cai aqui de novo.
  if (ehRobo(agente)) return;
  if (aparelho === 'android') location.replace(play);
  else if (aparelho === 'iphone' && CONFIG.iosNoAr) location.replace(linkDaApple(origem));
})();
"""

# O bloco do iPhone muda conforme a chave IOS_NO_AR.
BLOCO_LISTA = """<div id="iphone" class="lista">
      <h2 id="lista-titulo" data-t="lista_titulo">__T_lista_titulo__</h2>
      <p data-t="lista_texto">__T_lista_texto__</p>
      <!-- Sem JavaScript também funciona: abre a confirmação do Google. -->
      <form id="lista-iphone" method="post" action="__F_envio__">
        <label class="rotulo" for="lista-email" data-t="rotulo">__T_rotulo__</label>
        <input id="lista-email" type="email" name="__F_email__" required autocomplete="email" maxlength="254">
        <!-- A caixa começa desmarcada e é obrigatória. -->
        <label class="aceite"><input type="checkbox" name="__F_aceite__" value="__F_sim__" required>
          <span data-t="aceite">__T_aceite__</span></label>
        <!-- Invisíveis: o idioma da página e a origem da visita. -->
        <input type="hidden" id="lista-idioma" name="__F_idioma__" value="__T_lang__">
        <input type="hidden" id="lista-origem" name="__F_origem__" value="site">
        <button class="botao" id="avisar" type="submit" data-t="avisar">__T_avisar__</button>
      </form>
      <!-- Aqui aparece o "Tudo certo" ou o erro. Leitores de tela anunciam. -->
      <p id="lista-aviso" role="status" tabindex="-1"></p>
      <p class="miudo"><span data-t="consentimento">__T_consentimento__</span> <a id="politica" href="__LINK_POLITICA__" data-t="politica">__T_politica__</a></p>
      <p class="miudo" id="reserva"><span data-t="ou">__T_ou__</span> <a id="reserva-email" href="__RESERVA__">__EMAIL__</a></p>
    </div>"""
BLOCO_APPLE = """<div id="iphone"><a class="botao" id="apple" href="__APPLE__" data-t="apple">__T_apple__</a></div>"""

# O link da política fica ao lado do pedido de e-mail. Sem lista de espera
# (chave ligada), ele vai para o rodapé.
POLITICA_RODAPE = """
    <a id="politica" href="__LINK_POLITICA__" data-t="politica">__T_politica__</a>"""

MOLDE = """<!DOCTYPE html>
<!--
  SameSTORY — samestoryapp.com/baixar (D-CAMP-2)
  NÃO EDITE ESTE ARQUIVO À MÃO: ele é gerado pelo gerar_baixar.py.
  O texto escrito aqui é o inglês (o padrão do site); o script do fim da
  página troca pelo idioma do navegador. Sem JavaScript, os botões são links
  comuns. Nada é carregado de outro site e não há cookie nem rastreador.
  O e-mail da lista de espera só é enviado quando a pessoa aperta o botão.
-->
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__T_titulo__ | SameSTORY</title>
<meta name="description" content="__T_texto__">
<!-- Fora da busca do Google: é uma página de passagem, que leva à loja. Quem
     busca deve achar a página principal, que tem uma versão por idioma. -->
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="__PAGINA__">
<meta name="theme-color" content="#1A7A5E">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<!-- A prévia no WhatsApp, Instagram e afins -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="SameSTORY">
<meta property="og:url" content="__PAGINA__">
<meta property="og:title" content="__OG_TITULO__">
<meta property="og:description" content="__OG_DESC__">
<meta property="og:image" content="__DOMINIO__/og-capa.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<style>
/* As cores e os cantos são os da página principal. */
:root { --verde-pai:#1A7A5E; --coral:#E8604C; --bege:#FAF4EE; --texto:#1B2D4F; --texto-suave:#6F6253; --borda:#E8DDD2; }
* { box-sizing:border-box; margin:0; padding:0; }
[hidden] { display:none !important; }
body { font-family:'Nunito',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; background:var(--bege);
  color:var(--texto); line-height:1.55; min-height:100vh; display:flex; flex-direction:column; align-items:center;
  justify-content:center; padding:clamp(20px,5vw,48px) 20px; }
main { width:100%; max-width:460px; text-align:center; }
.icone { width:76px; height:76px; border-radius:20px; box-shadow:0 3px 10px rgba(13,27,42,.15); margin-bottom:18px; }
h1 { font-size:clamp(26px,6vw,34px); font-weight:900; line-height:1.18; overflow-wrap:break-word; }
h2 { font-size:19px; font-weight:800; }
p { font-size:16px; color:var(--texto-suave); }
#texto { margin:12px 0 24px; }
#botoes { display:flex; flex-direction:column; gap:16px; }
.botao { display:flex; align-items:center; justify-content:center; width:100%; min-height:54px; padding:14px 22px;
  border:2px solid var(--verde-pai); border-radius:14px; background:var(--verde-pai); color:#fff; font-size:17px;
  font-weight:800; line-height:1.25; text-decoration:none; }
.botao-secundario { background:transparent; color:var(--verde-pai); }
a:focus-visible, button:focus-visible, input:focus-visible { outline:3px solid var(--coral); outline-offset:3px; border-radius:6px; }
.lista { background:#fff; border:1px solid var(--borda); border-radius:18px; padding:20px; }
.lista .botao { margin:14px 0 10px; font-family:inherit; cursor:pointer; }
.lista .botao:disabled { opacity:.6; cursor:default; }
/* O formulário: letra de 17px, porque abaixo de 16px o iPhone dá zoom sozinho. */
#lista-iphone { margin-top:14px; text-align:start; }
.rotulo { display:block; font-size:15px; font-weight:800; margin-bottom:6px; }
#lista-email { width:100%; min-height:52px; padding:12px 14px; border:2px solid #8A7D6E; border-radius:12px;
  background:#fff; color:var(--texto); font-family:inherit; font-size:17px; }
.aceite { display:flex; align-items:flex-start; gap:12px; min-height:48px; padding:12px 0 4px; font-size:15px; cursor:pointer; }
.aceite input { flex:none; width:24px; height:24px; accent-color:var(--verde-pai); }
#lista-aviso { color:var(--texto); font-weight:800; overflow-wrap:break-word; outline:none; }
#lista-aviso:not(:empty) { margin:14px 0; }
.miudo { font-size:14px; }
.miudo a, .rodape a { color:var(--verde-pai); font-weight:800; display:inline-flex; align-items:center; min-height:48px; }
#qr { margin:0 auto 24px; }
#qr svg { display:block; width:clamp(180px,48vw,220px); height:auto; margin:0 auto 10px; background:#fff;
  border:1px solid var(--borda); border-radius:14px; }
.rodape { display:flex; flex-wrap:wrap; justify-content:center; gap:0 24px; margin-top:18px; font-size:15px; }
</style>
</head>
<body>
<main>
  <img class="icone" src="/img/icone.webp" alt="SameSTORY" width="128" height="128">
  <h1 id="titulo" data-t="titulo">__T_titulo__</h1>
  <p id="texto" data-t="texto">__T_texto__</p>
  <!-- O QR só aparece no computador; quem o desenha é o script. -->
  <div id="qr" hidden>
    <svg id="qr-svg" role="img" aria-label="__T_qr_alt__" shape-rendering="crispEdges"><path id="qr-tracos" fill="#000"/></svg>
    <p data-t="qr">__T_qr__</p>
  </div>
  <div id="botoes">
    <a class="botao" id="play" href="__PLAY__" data-t="play">__T_play__</a>
    __BLOCO_IPHONE__
  </div>
  <p class="rodape">
    <a id="site" href="__LINK_SITE__" data-t="site">__T_site__</a>__POLITICA_RODAPE__
  </p>
</main>
<script>
// Os textos nos 8 idiomas e os endereços, postos aqui pelo gerador.
var TEXTOS = __TEXTOS__;
var CONFIG = __CONFIG__;
__SCRIPT__</script>
</body>
</html>
"""


def conferir_chaves():
    """Para tudo, com um recado claro, se as chaves estiverem pela metade."""
    if IOS_NO_AR and not re.fullmatch(r"\d{6,12}", ID_APP_STORE):
        sys.exit("❌ IOS_NO_AR está ligado, mas ID_APP_STORE não tem o número do app. Nada foi mudado.")
    if CODIGO_PROVEDOR_APPLE and not re.fullmatch(r"\d+", CODIGO_PROVEDOR_APPLE):
        sys.exit("❌ CODIGO_PROVEDOR_APPLE deve ter só números. Nada foi mudado.")
    if {TEXTOS_HOME[c]["html_lang"] for c in ORDEM} != IDIOMAS_DO_FORMULARIO:
        sys.exit("❌ Os idiomas do site e os do formulário do Google não batem. Nada foi mudado.")
    if IOS_NO_AR and not CODIGO_PROVEDOR_APPLE:
        print("  ⚠️  Sem CODIGO_PROVEDOR_APPLE: a App Store não vai contar de onde a pessoa veio.")


def para_script(dados):
    """Escreve os dados dentro do <script> sem risco de fechar a etiqueta."""
    return json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def montar():
    """Monta a página: o inglês escrito no HTML e os 8 idiomas no script."""
    textos = {}
    for cod in ORDEM:
        # O assunto e o corpo do e-mail já estão dentro do link; não se repetem.
        T = {k: v for k, v in TEXTOS[cod].items() if k not in ("assunto", "corpo")}
        T.update(lang=TEXTOS_HOME[cod]["html_lang"], play=TEXTOS_HOME[cod]["btn_play"],
                 apple=TEXTOS_HOME[cod]["btn_app_store"], link_reserva=link_de_reserva(cod),
                 link_politica="/" + ARQ[cod]["priv"], link_site=CAMINHO[cod])
        textos[cod] = T
    ingles = textos["en"]
    pagina = f"{DOMINIO}/baixar/"
    config = dict(play=LINK_PLAY, campanha=CAMPANHA, pagina=pagina, gaveta=CHAVE_IDIOMA,
                  iosNoAr=IOS_NO_AR, idApple=ID_APP_STORE, provedor=CODIGO_PROVEDOR_APPLE)
    # Sem JavaScript, a origem é sempre "site":
    bilhete = urllib.parse.quote(f"utm_source=site&utm_medium=social&utm_campaign={CAMPANHA}", safe="")

    html = MOLDE.replace("__BLOCO_IPHONE__", BLOCO_APPLE if IOS_NO_AR else BLOCO_LISTA)
    html = html.replace("__POLITICA_RODAPE__", POLITICA_RODAPE if IOS_NO_AR else "")
    trocas = {
        "__RESERVA__": e(ingles["link_reserva"]), "__EMAIL__": EMAIL,
        "__APPLE__": f"https://apps.apple.com/app/apple-store/id{ID_APP_STORE}",
        "__PLAY__": e(f"{LINK_PLAY}&referrer={bilhete}"),
        "__LINK_SITE__": ingles["link_site"], "__LINK_POLITICA__": ingles["link_politica"],
        "__OG_TITULO__": e(TEXTOS_HOME["en"]["og_title"]), "__OG_DESC__": e(ingles["texto"]),
        "__PAGINA__": pagina, "__DOMINIO__": DOMINIO,
    }
    trocas.update({f"__T_{k}__": e(v) for k, v in ingles.items()})
    trocas.update({f"__F_{k}__": e(v) for k, v in FORMULARIO.items()})
    for lacuna, valor in trocas.items():
        html = html.replace(lacuna, valor)
    sobra = re.findall(r"__(?!TEXTOS|CONFIG|SCRIPT)[A-Za-z_]+?__", html)
    if sobra:
        sys.exit(f"❌ Lacuna sem texto: {sobra}. Nada foi mudado.")
    return (html.replace("__TEXTOS__", para_script(textos))
                .replace("__CONFIG__", para_script(config)).replace("__SCRIPT__", SCRIPT))


def main():
    conferir_chaves()
    destino = SITE / "baixar" / "index.html"
    html = montar()                       # monta tudo antes de gravar
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(html, encoding="utf-8")
    print(f"  ✅ /baixar → baixar/index.html ({len(html.encode()) // 1024} KB)")
    print("  iPhone:", "vai para a App Store" if IOS_NO_AR else
          "lista de espera pelo formulário da página")


if __name__ == "__main__":
    main()
