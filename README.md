# samestoryapp-site

O site samestoryapp.com (GitHub Pages: o push no `main` publica na hora).
As páginas principais e as das estórias são **geradas** por scripts; não
edite os `index.html` à mão. As decisões estão em `docs/decisoes/D-SITE.md`,
no repositório do app.

## Gerar as páginas

```bash
python3 gerar_paginas_estorias.py   # as páginas /e/<id>/ das estórias (8 idiomas)
python3 gerar_home.py               # a página principal (8 idiomas) e o sitemap.xml
python3 gerar_baixar.py             # a página /baixar (o link da campanha)
```

Os 8 idiomas: português do Brasil (na raiz, `/`), português de Portugal
(`/pt-pt/`), inglês, espanhol, italiano, alemão, francês e holandês. Quem
chega de fora em `samestoryapp.com/` ou `/e/<id>/` vai para o idioma do
navegador; fora dos 8, para o inglês. A escolha feita na faixa de idiomas
fica lembrada no navegador (D-SITE-9). As políticas, os termos, a exclusão de
conta, a página das crianças e o "Sobre nós" também existem nos 8 idiomas; as de
Portugal ficam em `/pt-pt/`, com os mesmos nomes das do Brasil (D-SITE-15).

## Para imprimir e YouTube (D-SITE-11 e D-SITE-12)

O `gerar_paginas_estorias.py` também cuida do "Para imprimir", com a mesma
regra do app:

- **Página de colorir e caderno de atividades de todas as histórias publicadas**
  (D-COLOR-17; as "em breve" entram quando forem liberadas e os scripts rodarem
  de novo). Os arquivos vêm do app para `imprimir/<id>/` (`colorir.pdf`,
  `colorir.webp`, `atividades.pdf`).
- **Só nas grátis:** a história inteira, para ler ou imprimir (`/ler/<id>/` e
  `/ler/<id>/<idioma>/`). O texto inteiro das pagas fica só no app, para assinante.
- **Galeria** nos 8 idiomas: `/colorir/`, `/pt-pt/colorir/`,
  `/en/coloring-pages/`, `/es/dibujos-para-colorear/`, `/it/disegni-da-colorare/`,
  `/de/malvorlagen/`, `/fr/coloriages/`, `/nl/kleurplaten/`.
- **Todas as folhas num PDF só** (`imprimir/samestoryapp-colorir.pdf`, ~1,5 MB).
  Ele é montado pela biblioteca `pypdf`, que fica na caixinha do app. Se ela
  faltar, o site sai sem o botão "imprimir todas". Para instalar, rode na
  pasta do app: `scripts/.venv/bin/python -m pip install pypdf==7.4.2`.
- **Nada disso fica dentro de `/e/`:** o app do Android abre sozinho tudo o
  que começa com `/e/`, e aí o PDF não abriria.
- As pastas `imprimir/` e `ler/` são só do script: ele mesmo apaga o que não
  vale mais (por exemplo, uma história que deixou de ser grátis).

Canais do YouTube: `@samestoryappbr` no português (Brasil e Portugal) e
`@samestoryapp` nos outros idiomas (`canal_youtube()` no `gerar_home.py`).

## Estórias e personagens novos (D-UNI-13)

Entram sozinhos: a estória, quando foi agendada ou liberada pelo
`publicar_estoria.py`; o personagem, quando tem ao menos uma estória no site.
Nome e descrição vêm da ficha `universos/<id>/universo.json`, no projeto do app.
A miniatura da capa e o retrato são criados na hora se faltarem; para refazer um
deles, apague o arquivo em `img/` e rode o `gerar_home.py` de novo.

## Estórias "em breve" (D-SITE-10)

A tabela `EM_BREVE`, no topo do `gerar_home.py`, lista as estórias agendadas
no app, com a **mesma data e hora de Brasília do `--agendar`**. Elas ganham o
selo "Em breve · 1 jan." na capa e a frase "Chega ao app em …" na página
delas. No dia e hora marcados, o selo e a frase somem sozinhos.

- **Estória nova (que não está no `catalog.json`)?** Não precisa de linha na
  tabela: o `publicar_estoria.py` deixa a data anotada ao lado dela e o site a
  lê sozinho (D-UNI-13). É só rodar os dois scripts e publicar, ao agendar e
  de novo depois de liberada.
- **Agendou de novo uma do lançamento?** Acrescente a linha na tabela, rode os
  dois scripts e publique.
- **Uma estória foi liberada?** Apague a linha dela, rode os dois scripts e
  publique (para o HTML ficar certo também sem JavaScript).
- Hoje: Fernando 05 (01/01/2027), Bebê Luca 06 (01/02/2027) e Dudu 06
  (01/03/2027), sempre às 07:00 de Brasília.

## O link da campanha: `/baixar` (D-CAMP-2)

Um endereço só para anúncio, criador e matéria. No Android ele abre a Play, no
iPhone mostra "em breve" e a lista de espera, no computador mostra os botões e
um QR com a mesma origem:

```
https://samestoryapp.com/baixar?origem=<nome>&meio=<meio>
```

- **`origem`:** letras sem acento, números, `_` e `-`. **Use até 30 letras** (é o
  limite da Apple; o app aceita até 36, e acima disso vira `site`). Não use
  `samestoryapp`, `google_ads`, `organico`, `desconhecido` nem `outro`: o app já
  usa esses nomes.
- **`meio`:** `pago`, `criador`, `imprensa` ou `social`. Sem ele, ou com outra
  palavra, vira `social`.
- **Nunca ponha dado pessoal no link** (e-mail, telefone). Para um criador, use
  o nome público do perfil.

| Onde | Link |
|---|---|
| Anúncio do Google (app) | **não usa o `/baixar`**: o Google leva direto à Play e marca sozinho |
| Impulsionar no Instagram | `samestoryapp.com/baixar?origem=insta_pago&meio=pago` |
| Bio do Instagram | `samestoryapp.com/baixar?origem=insta_bio&meio=social` |
| Um criador | `samestoryapp.com/baixar?origem=nome_do_perfil&meio=criador` |
| Uma matéria | `samestoryapp.com/baixar?origem=nome_do_jornal&meio=imprensa` |

A página não entra na busca do Google (`noindex`) nem no `sitemap.xml`, de
propósito: ela é só passagem para a loja.

**Lista de espera do iPhone (D-CAMP-3):** a pessoa escreve o e-mail na própria
página, e ele cai no formulário do Google `SameSTORY - Lista de espera do iPhone`
(os endereços estão em `FORMULARIO`, no topo do `gerar_baixar.py`).

- **Não mude o texto das opções do formulário** (idiomas e a frase do "sim"): o
  Google passaria a recusar os envios sem avisar ninguém.
- **Uma vez por semana, faça um envio de teste** em `/baixar?origem=teste#iphone`,
  confira em Formulários → Respostas e apague a resposta.
- **Prazo prometido na política:** apagar a lista em até 30 dias depois do aviso.

**No dia em que o app chegar à App Store:**

1. No topo do `gerar_baixar.py`: `IOS_NO_AR = True`, `ID_APP_STORE` com os
   números do app e `CODIGO_PROVEDOR_APPLE` com o código da nossa conta.
2. No topo do `gerar_home.py`: `LINK_APP_STORE` com o endereço do app (o botão
   aparece e a linha "No iPhone em breve" some).
3. Rode `python3 gerar_baixar.py`, `python3 gerar_paginas_estorias.py` e
   `python3 gerar_home.py`, confira e publique.

## No dia do lançamento (D-SITE-8)

✅ **Feito em 17/12/2026:** o app está público na Google Play e a chave
`APP_PUBLICADO` está em `True`. Os passos abaixo ficam como registro:

1. No topo do `gerar_home.py`, mude `APP_PUBLICADO = False` para `APP_PUBLICADO = True`.
2. Rode `python3 gerar_paginas_estorias.py` e depois `python3 gerar_home.py`.
3. Confira uma página (por exemplo `index.html`) e publique (commit e push).

Os botões "Disponível no Google Play" aparecem no topo e no fim da página, no
idioma de cada página. Quem chegou por um link nosso (ex.: a memória
compartilhada pelo app) leva junto, para a Play, a origem da visita.

**Quando o app chegar à App Store:** siga também a seção do `/baixar`, acima. Ponha o endereço em `LINK_APP_STORE` (no
mesmo lugar do `gerar_home.py`), rode os dois scripts e publique. O botão
"App Store" aparece ao lado do da Play.
