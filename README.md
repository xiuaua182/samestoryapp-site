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

## No dia do lançamento (D-SITE-8)

Hoje a página principal mostra "Avise-me quando lançar". No dia em que o app
ficar público na Google Play:

1. No topo do `gerar_home.py`, mude `APP_PUBLICADO = False` para `APP_PUBLICADO = True`.
2. Rode `python3 gerar_paginas_estorias.py` e depois `python3 gerar_home.py`.
3. Confira uma página (por exemplo `index.html`) e publique (commit e push).

Os botões "Disponível no Google Play" aparecem no topo e no fim da página, no
idioma de cada página. Quem chegou por um link nosso (ex.: a memória
compartilhada pelo app) leva junto, para a Play, a origem da visita.

**Quando o app chegar à App Store:** ponha o endereço em `LINK_APP_STORE` (no
mesmo lugar do `gerar_home.py`), rode os dois scripts e publique. O botão
"App Store" aparece ao lado do da Play.
