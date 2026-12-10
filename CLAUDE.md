# App iPad Push / Pull

Web app (PWA) hors ligne générée à partir du dashboard « Trajectoire Push / Pull v2 »
(artefact claude.ai, slug 6d8559d5-2de1-4402-a780-f2d11124f0f3, fichier `project/Main.dc.html`).

- `source/Main.dc.html` : copie du fichier du dashboard (données + gabarit + logique).
- `src/runtime.js` : moteur de rendu autonome (Preact) qui remplace le moteur interne de Claude.
- `build.py` : génère le site dans `docs/`.
- Publication : la branche `gh-pages` (contenu de `docs/`) est servie par GitHub Pages à
  https://terouannedonatien-glitch.github.io/push-pull-app/

## Mettre à jour l'app
1. Télécharger le fichier `project/Main.dc.html` de l'artefact (outil claude-artifacts `read_file`
   avec `paths`), sur disque.
2. `./update.sh <chemin du fichier téléchargé>` : ne publie rien si le fichier n'a pas changé.
