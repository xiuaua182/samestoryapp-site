# samestoryapp-site

O site samestoryapp.com (GitHub Pages: o push no `main` publica na hora).
As páginas principais e as das estórias são **geradas** por scripts; não
edite os `index.html` à mão. As decisões estão em `docs/decisoes/D-SITE.md`,
no repositório do app.

## Gerar as páginas

```bash
python3 gerar_paginas_estorias.py   # as páginas /e/<id>/ das estórias (8 idiomas)
python3 gerar_home.py               # a página principal (8 idiomas) e o sitemap.xml
```

Os 8 idiomas: português do Brasil (na raiz, `/`), português de Portugal
(`/pt-pt/`), inglês, espanhol, italiano, alemão, francês e holandês. Quem
chega de fora em `samestoryapp.com/` ou `/e/<id>/` vai para o idioma do
navegador; fora dos 8, para o inglês. A escolha feita na faixa de idiomas
fica lembrada no navegador (D-SITE-9). As políticas, termos e "Sobre nós"
continuam em 7 idiomas (Portugal usa as do Brasil).

## Estórias "em breve" (D-SITE-10)

A tabela `EM_BREVE`, no topo do `gerar_home.py`, lista as estórias agendadas
no app, com a **mesma data e hora de Brasília do `--agendar`**. Elas ganham o
selo "Em breve · 1 jan." na capa e a frase "Chega ao app em …" na página
delas. No dia e hora marcados, o selo e a frase somem sozinhos.

- **Agendou uma estória no app?** Acrescente a linha na tabela, rode os dois
  scripts e publique.
- **Uma estória foi liberada?** Apague a linha dela, rode os dois scripts e
  publique (para o HTML ficar certo também sem JavaScript).
- Hoje: Fernando 05 (01/01/2027), Bebê Luca 06 (01/02/2027) e Dudu 06
  (01/03/2027), sempre às 07:00 de Brasília.

## No dia do lançamento (D-SITE-8)

✅ **Feito em 17/12/2026:** o app está público na Google Play e a chave
`APP_PUBLICADO` está em `True`. Os passos abaixo ficam como registro:

1. No topo do `gerar_home.py`, mude `APP_PUBLICADO = False` para `APP_PUBLICADO = True`.
2. Rode `python3 gerar_paginas_estorias.py` e depois `python3 gerar_home.py`.
3. Confira uma página (por exemplo `index.html`) e publique (commit e push).

Os botões "Disponível no Google Play" aparecem no topo e no fim da página, no
idioma de cada página. Quem chegou por um link nosso (ex.: a memória
compartilhada pelo app) leva junto, para a Play, a origem da visita.

**Quando o app chegar à App Store:** ponha o endereço em `LINK_APP_STORE` (no
mesmo lugar do `gerar_home.py`), rode os dois scripts e publique. O botão
"App Store" aparece ao lado do da Play.
