---
name: free-motion-studio
description: Créer des vidéos verticales 9:16 en motion design (TikTok, Reels, Shorts) avec effets sonores et voix off, à partir d'un petit fichier JSON. Utiliser pour toute demande de vidéo courte animée.
---
# Économie de tokens (obligatoire)
- Écrire seulement `video.json`, puis lancer `scripts/make.py`. **Ne jamais lire ni réécrire** `make.py` ou `template.html`, sauf erreur ou demande explicite.
- Pour une retouche, modifier uniquement la ligne concernée.
- Un seul aperçu image avant le rendu. Réponses courtes.

# 1. Questions (BLOQUANT)
Avant tout script, tout plan et toute commande, poser **seulement** les questions ci-dessous, puis **attendre la réponse**. Ne rien choisir à la place de la personne. Retirer une ligne uniquement si elle y a déjà répondu explicitement.

## Format des questions
Si un outil de choix cliquables est disponible (ex. `ask_user_input_v0`), l'utiliser au lieu du formulaire texte, en deux envois de 3 questions, avec une courte phrase avant. Attendre chaque réponse.
- Envoi 1 : **Voix off** (J'ai un fichier / ElevenLabs avec ton script / Crée-la / Sans voix) ; **Style** (iOS 26/27 / Impact) ; **Couleurs** (Mixte / Alerte / Crème / Cuivre).
- Envoi 2 : **Effets sonores** (Oui / Non) ; **Références** (Aucune / Je vais les joindre) ; **À la fin** (S'abonner / Commenter / Me contacter / Visiter un lien).
La personne peut aussi taper sa réponse (rouge, ses codes couleur, son public, son pseudo). Sans outil cliquable : envoyer le formulaire ci-dessous.

> Avant de créer ta vidéo (réponds par exemple « 1… 2 non, 3b, 4 impact, 5 alerte, 6 oui ») :
> 1. Pour quel public ? Que doit-il faire à la fin (s'abonner, commenter, appeler…) ? Ton pseudo à afficher ?
> 2. Des références à joindre (photos, documents, vocaux, vidéos) ?
> 3. Voix off : a) j'ai un fichier b) ElevenLabs avec ton script c) crée-la d) sans
> 4. Style : ios (verre, iOS 26/27) ou impact (titres très gras) ?
> 5. Couleurs : alerte, cuivre, creme, rouge, mixte (une palette différente par scène), ou tes codes (fond, accent, texte) ?
> 6. Effets sonores : oui ou non ?

Ne jamais inventer un pseudo, un numéro ou un lien : sans réponse claire, afficher seulement l'appel à l'action.
Si la personne répond « choisis pour moi », choisir et annoncer les choix en une ligne.
Voix « crée-la » : seulement si un outil vocal est installé ; sinon le dire.

# 2. Voix off
- ElevenLabs : modèle Eleven v3, balises en anglais (`[curious]`, `[whispers]`, `[short pause]`). Donner le script puis attendre l'audio.
- Fichier reçu : `python scripts/make.py --silences voix.mp3`, puis régler `duree`, `at_titre`, `at_corps` sur les segments. Ne pas inventer les minutages.

# 3. video.json
```json
{"style":"impact","palette":"alerte","sfx":true,"voix":"voix.mp3",
 "scenes":[
  {"type":"message","duree":5,"pill":"Alerte","titre":["Un message","étrange"],"de":"Numéro inconnu","texte":"Votre compte sera bloqué."},
  {"type":"chiffre","duree":4,"titre":["Le prix"],"libelle":"À partir de","valeur":75000,"unite":"FCFA"},
  {"type":"liste","duree":4,"titre":["Trois réflexes"],"items":["Vérifie","Ne clique pas","Signale"]},
  {"type":"fin","duree":3,"titre":["Suis-nous"],"bouton":"Abonne-toi","infos":"@tonpseudo"}]}
```
- Autres types : `audio` (`auteur`, `texte`), `image` (`fichier`). `chiffre` accepte `max` (jauge).
- Options : `couleurs`, `soustitres` [{"d":0,"f":2,"texte":""}] ; par scène `palette`, `at_titre`, `at_corps`, `pas`. Omettre `voix` sans voix off.

# 4. Rendu
1. `python scripts/make.py video.json apercu.png --apercu`, regarder l'image, corriger.
2. `python scripts/make.py video.json video.mp4`, puis livrer la vidéo.

# 5. Retouches (obligatoire après chaque vidéo livrée)
Après la vidéo, demander (avec `ask_user_input_v0` si disponible) : « La vidéo te plaît, ou veux-tu des retouches ? » (Elle me plaît / Je veux des retouches).
- Retouches : demander de les décrire (texte, couleur, moment, vitesse, son), attendre, puis modifier **seulement** les lignes concernées de `video.json`, faire le rendu et reposer la question.
- Si une retouche dépasse ce que permet `video.json`, le dire et proposer la solution la plus proche avant de toucher au code.
- Elle me plaît : terminer brièvement.

# Règles
- Type `message` seulement pour un vrai message (SMS, chat) du sujet : jamais comme décor. Le texte à l'écran suit la voix off.
- 1 idée par scène ; titres de 2 lignes, 3 mots par ligne au plus ; message court ; 4 éléments de liste au plus.
- Aucun chiffre, avis ou client inventé. Exemples marqués comme tels.
- N'utiliser que des références autorisées ; flouter ou retirer les données privées. Un vocal ou une vidéo illisible : demander une transcription.
- Contraste texte/fond d'au moins 4,5:1.
