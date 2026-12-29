# Version 2 → version 3

| Fonction | v2 | v3 |
|---|---|---|
| Questions avant création | 6 choix | conservées, plus produit/objectif et directions artistiques |
| Valeurs par défaut débutant | « choisis pour moi » | plus 4 directions prêtes |
| Produit | image plate, carte inclinée | plus 4 objets 3D, éclairage, reflet, 5 mouvements |
| Parallaxe | non | 3 plans de particules |
| Titres | apparition floutée | plus masque, mot, cinétique, échelle, déformation, audio |
| Transitions | zoom, glisse, balayage, bascule, fondu en alternance | plus iris, volet, traversée, montée et mode `auto` |
| Storyboard | non | fichier Markdown par scène |
| Voix | silences listés, réglage à la main | plus `--caler` et sous-titres mot à mot |
| Effets sonores | volume fixe | plus son « montée » et baisse sous la voix (`mix: auto`) |
| Contrôle qualité | non | avant rendu (fichiers, durée, mise en page) et après (résolution, audio) |
| Voix plus longue que la vidéo | **coupée sans avertir** | export refusé avec explication |
| Scènes et fonctions v2 | — | toutes conservées, `template.html` inchangé |

Changement de comportement voulu : un projet avec fichier manquant, type ou palette inconnus, voix trop longue ou texte hors cadre est maintenant arrêté avec un message clair.
