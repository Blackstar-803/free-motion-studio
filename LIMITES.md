# Limites connues

- La 3D couvre 4 formes géométriques. Pas d'import de modèle 3D (GLB, OBJ), pas de reconstruction d'un objet à partir d'une photo.
- Éclairage et reflets simulés (ombrage par face, miroir au sol) : pas de ray tracing. La bouteille et la canette sont faites de facettes. Reflet absent en 16:9.
- `--caler` estime les mots d'après les silences et leur longueur : pas de reconnaissance vocale, et il ne vérifie pas que l'audio dit bien la narration. Décalages possibles de quelques dixièmes ; une voix avec musique de fond le perturbe.
- Le contrôle de mise en page mesure un instant par scène et par sous-titre : il ne juge ni l'esthétique ni le contraste.
- Le skill ne génère pas de voix sans outil vocal installé.
- Pas de musique de fond. Aucun rendu de l'entrée ElevenLabs réelle n'a été testé avec la version 3.
- Testé dans un environnement Linux seulement. Le comportement conversationnel n'a pas été testé avec d'autres modèles ni sur un autre compte.
- Le storyboard est écrit avant le rendu : ses effets sonores sont résumés, et une transition `auto` n’y est pas encore nommée.
- Rendu lent : environ 8 s de calcul par seconde de vidéo sur 1 cœur.
