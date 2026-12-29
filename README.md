# Free Motion Studio 🎬

Skill **gratuit et open source** pour Claude : crée des vidéos motion design verticales (9:16) avec effets sonores synchronisés et voix off facultative.

## Ce qu'il fait
- Pose les bonnes questions avant de créer (voix, style, couleurs, sons, références).
- Deux styles : **iOS 26/27** (verre) et **Impact** (titres très gras).
- Palettes prêtes ou couleurs personnalisées.
- Propose des retouches après chaque vidéo.
- **Version 3** : analyse du brief et directions artistiques, produits en **3D** (boîte, téléphone, canette, bouteille), 6 animations de titres, transitions choisies selon la scène, storyboard, calage de la voix avec sous-titres mot à mot, contrôle qualité avant et après export.
- Consomme peu : Claude écrit un petit fichier, le code fait le reste.

## Installation
1. Sur la page GitHub : **Code → Download ZIP**.
2. Dans Claude, active l'exécution de code, puis va sur https://claude.ai/plugins → **Add → Upload plugin**.
3. Dans une nouvelle conversation : « Crée-moi une vidéo de 15 secondes sur… »

Exemple de publicité : `python scripts/make.py exemples/produit.json video.mp4`.

Documentation : [champs version 3](references/nouveautes.md) · [installation](INSTALLATION.md) · [comparaison](COMPARAISON.md) · [tests](TESTS.md) · [limites](LIMITES.md).

## Gratuit, avec ses limites
Le skill est gratuit. Les limites d'utilisation de votre compte Claude, et d'ElevenLabs si vous l'utilisez, restent applicables. La qualité dépend aussi du modèle : relisez toujours la vidéo avant de publier.

## Prérequis techniques
Python, numpy, Playwright (Chromium) et FFmpeg dans l'environnement d'exécution.

## Auteur
Oumarou Abdoul-Halime, étudiant en IA et Big Data à Lomé (Togo).

## Licence
MIT. La police Inter a sa propre licence (`assets/fonts`).
