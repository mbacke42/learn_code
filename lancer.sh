#!/bin/bash
# Installe ce qu'il faut la première fois, puis ouvre l'application.
cd "$(dirname "$0")" || exit 1
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then
  echo "Il faut Python 3.9 ou plus récent. Ta version : $(python3 --version 2>&1)"
  exit 1
fi
# On réinstalle seulement si la liste des bibliothèques a changé.
if ! cmp -s requirements.txt .venv/pret; then
  echo "J'installe les bibliothèques dans ce dossier. Cela peut prendre plusieurs minutes, sans rien afficher..."
  { [ -x .venv/bin/python ] || python3 -m venv .venv; } && .venv/bin/python -m pip install -q -r requirements.txt && bash mac_xgboost.sh && cp requirements.txt .venv/pret || {
    echo "L'installation n'est pas complète. Copie le message ci-dessus à Claude."
    .venv/bin/python -c 'import fastapi, uvicorn, pandas, sklearn' 2>/dev/null || exit 1
    echo "L'application s'ouvre quand même, mais certaines leçons peuvent ne pas marcher."; }
fi
exec .venv/bin/python app.py "$@"
