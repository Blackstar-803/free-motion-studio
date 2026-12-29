# Installation

## Dans Claude
1. Active l'exécution de code (réglages de Claude).
2. Va sur https://claude.ai/plugins → **Add → Upload plugin**, puis choisis `free-motion-studio-main.zip`.
3. Si la version 2 est déjà installée, désactive-la ou supprime-la (menu à trois points) pour éviter un doublon. Garde son ZIP.
4. Nouvelle conversation : « Crée une publicité de 15 secondes pour mon produit » et joins une photo.

## Sur ton ordinateur
Python 3.10+, FFmpeg, puis `pip install numpy playwright && playwright install chromium`. Aucune nouvelle dépendance par rapport à la version 2.

```
python scripts/make.py exemples/produit.json video.mp4
python tests/test.py --ancien /chemin/vers/version2
```
