#!/usr/bin/env bash
# Met à jour l'app à partir d'un nouveau fichier du dashboard.
# Usage : ./update.sh /chemin/vers/Main.dc.html
set -euo pipefail
cd "$(dirname "$0")"
NEW="$1"
if cmp -s "$NEW" source/Main.dc.html; then echo "Aucun changement : rien à publier."; exit 0; fi
cp "$NEW" source/Main.dc.html
python3 build.py
git add -A
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -qm "Mise à jour des données du dashboard ($(date -u +%Y-%m-%d))"
git push -q origin main
git branch -D gh-pages >/dev/null 2>&1 || true
git subtree split -q --prefix docs -b gh-pages
git push -q -f origin gh-pages
echo "Publié."
