#!/usr/bin/env bash
# Met à jour l'app à partir d'un nouveau fichier du dashboard.
# Usage : ./update.sh /chemin/vers/Main.dc.html
# Rien n'est publié si le site généré plante dans le navigateur (tests/smoke.js).
set -euo pipefail
cd "$(dirname "$0")"
NEW="$1"
if cmp -s "$NEW" source/Main.dc.html; then echo "Aucun changement : rien à publier."; exit 0; fi
cp "$NEW" source/Main.dc.html
annule() { git checkout -q -- source docs; git clean -qfd docs; echo "ÉCHEC : $1. Rien n'a été publié."; exit 1; }
python3 build.py || annule "le build a échoué"
node tests/smoke.js docs || annule "l'app plante dans le navigateur"
ALERTE=""
python3 tests/check_bindings.py >/tmp/pp-bindings.txt 2>&1 || ALERTE="ATTENTION : le gabarit du dashboard a changé, le design de l'app est à mettre à jour (détail ci-dessous)."
git add -A
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -qm "Mise à jour des données du dashboard ($(date -u +%Y-%m-%d))"
git push -q origin main
git branch -D gh-pages >/dev/null 2>&1 || true
git subtree split -q --prefix docs -b gh-pages
git push -q -f origin gh-pages
echo "Publié."
if [ -n "$ALERTE" ]; then echo "$ALERTE"; cat /tmp/pp-bindings.txt; fi
