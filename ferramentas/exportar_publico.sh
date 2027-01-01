#!/bin/bash
# Copia para a pasta do repositório público só o que pode ser publicado
# (sem PLANO.md, PESQUISA.md, assets/ybot.js, passos/*.json, vídeos, dados brutos e PDFs).
# Uso: ferramentas/exportar_publico.sh [destino]; depois, no destino: git add -A, commit e push.
set -euo pipefail
ORIGEM="$(cd "$(dirname "$0")/.." && pwd)"
DESTINO="${1:-$ORIGEM/../catalogo-passos-frevo-publico}"
mkdir -p "$DESTINO"
cd "$ORIGEM"
LISTA=(index.html CNAME README.md LICENSE LICENSE-DADOS.md .gitignore
  assets/icones.js assets/manequim.js assets/corpos-gnm.js assets/previa.jpg
  passos/*.js
  ferramentas/*.py ferramentas/recortes.txt ferramentas/exportar_publico.sh
  fontes/frevo-online-videos.txt fontes/manequim/LICENSE fontes/manequim/male_base_mesh.glb fontes/gnm/LICENSE
  referencias/LEIA.md capturas/*.png)
# Limpa o destino, menos o .git, para que arquivo retirado aqui também saia lá.
find "$DESTINO" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
for f in "${LISTA[@]}"; do mkdir -p "$DESTINO/$(dirname "$f")"; cp "$f" "$DESTINO/$f"; done
touch "$DESTINO/.nojekyll"
echo "exportado para $DESTINO ($(cd "$DESTINO" && find . -type f ! -path './.git/*' | wc -l | tr -d ' ') arquivos)"
