#!/bin/bash
# Sur Mac, XGBoost a besoin d'un composant (libomp) que scikit-learn fournit déjà
# dans ce dossier. On indique à XGBoost où le trouver. Rien n'est changé ailleurs.
cd "$(dirname "$0")" || exit 0
marche() { .venv/bin/python -c 'import sklearn, xgboost' 2>/dev/null; }
[ "$(uname)" = Darwin ] || exit 0
marche && exit 0
paquets=$(.venv/bin/python -c 'import sysconfig; print(sysconfig.get_paths()["platlib"])')
lib="$paquets/xgboost/lib/libxgboost.dylib"
if [ -f "$lib" ] && [ -f "$paquets/sklearn/.dylibs/libomp.dylib" ]; then
  install_name_tool -rpath /opt/homebrew/opt/libomp/lib "@loader_path/../../sklearn/.dylibs" "$lib" 2>/dev/null
  codesign --force --sign - "$lib" 2>/dev/null
fi
marche || echo "XGBoost ne démarre pas encore. Le reste de l'application marche. Pour l'activer : brew install libomp"
exit 0
