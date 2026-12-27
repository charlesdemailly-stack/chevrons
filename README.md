# Chevrons

Jeu de plateau pour 1 à 4 joueurs, sur une même tablette ou un même téléphone. Jeu personnel, à jouer en famille.

L'application s'installe depuis Safari sur l’iPad ou l’iPhone (Partager, puis Sur l'écran d'accueil) et fonctionne ensuite sans connexion.

- `index.html`, `sw.js`, `manifest.webmanifest`, `icones/` : fichiers publiés, construits automatiquement.
- `source/jeu.html` : le jeu. Après une modification : `python3 source/construire.py`.
- `source/regles/` : scripts qui ont dessiné les scènes animées des règles (déjà intégrées dans `jeu.html`).

## Langues

Tous les textes sont dans le bloc `TEXTS` de `source/jeu.html`. Pour ajouter une langue : copier le bloc `en`, le traduire, puis inscrire la langue dans `LANGS`.
