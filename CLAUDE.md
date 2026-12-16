# App iPad Push / Pull

Web app (PWA) hors ligne générée à partir du dashboard « Trajectoire Push / Pull v2 »
(artefact claude.ai, slug 6d8559d5-2de1-4402-a780-f2d11124f0f3, fichier `project/Main.dc.html`).

- `source/Main.dc.html` : copie du fichier du dashboard. L'app n'en reprend que le script
  (données + logique `renderVals()`), pas le gabarit ni le CSS.
- Onglet Bilan (semaine, mois, depuis le début) : la logique (`blBase`, `blAgg`, `vBilan`) vit dans le script
  du dashboard ; son gabarit existe en deux versions, dans le dashboard et dans `design/template.html`
  (mêmes liaisons `{{bl.*}}`, classes `bl-*` stylées dans chaque fichier).
- `design/template.html` : gabarit de l'app (même syntaxe `{{}}`, `<sc-if>`, `<sc-for>`),
  avec des macros `@@...@@` développées par `build.py`.
- `design/style.css` : design de l'app (thèmes clair et sombre, polices Geist en local).
- `src/runtime.js` : moteur de rendu autonome (Preact) qui remplace le moteur interne de Claude.
- `build.py` : génère le site dans `docs/`.
- `tests/smoke.js` : ouvre toutes les vues sur iPad et iPhone, clair et sombre ; échoue à la
  moindre erreur JavaScript. `node tests/smoke.js docs <dossier>` enregistre aussi les captures.
- `tests/check_bindings.py` : vérifie que le gabarit de l'app affiche exactement les mêmes
  données que le dashboard. S'il échoue, le dashboard a changé de gabarit : reporter
  l'ajout ou le retrait dans `design/template.html`.
- Publication : la branche `gh-pages` (contenu de `docs/`) est servie par GitHub Pages à
  https://terouannedonatien-glitch.github.io/push-pull-app/

## Mettre à jour l'app
1. Télécharger le fichier `project/Main.dc.html` de l'artefact (outil claude-artifacts `read_file`
   avec `paths`), sur disque.
2. `./update.sh <chemin du fichier téléchargé>` : ne publie rien si le fichier n'a pas changé
   ou si l'app plante au test ; signale par « ATTENTION » un changement de gabarit du dashboard.
