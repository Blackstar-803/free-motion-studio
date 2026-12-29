# Champs de la version 3 (tous facultatifs)

## Global
- `direction` : luxe, tech, energie, doux. Remplit seulement les champs absents (style, palette, typo, transition, fond, profondeur, mix).
- `palette` en plus : `luxe`, `tech`, `doux`.
- `typo` (global ou par scène) : `flou` (défaut), `masque`, `mot`, `cinetique`, `echelle`, `deforme`, `audio` (le titre pulse avec le volume de la voix).
- `transition` : `auto` (choisie selon la scène), ou par scène `iris`, `volet`, `traversee`, `montee`, plus zoom, glisse, balayage, bascule, fondu.
- `profondeur` : true (particules sur 3 plans, effet de parallaxe).
- `mix` : `auto` baisse les effets quand la voix parle.
- `duree_cible` (secondes), `titre_video`.
- Par scène : `narration` (texte dit ; les balises entre crochets sont ignorées dans les sous-titres).

## Scène `produit` (vraie 3D)
```json
{"type":"produit","forme":"bouteille","fichier":"etiquette.png","mouvement":"revelation","duree":5,"titre":["Voici","Aura"],"accroche":"Nouveau"}
```
- `forme` : `boite`, `telephone`, `canette`, `bouteille`.
- Images : `fichier` (face avant ; étiquette enroulée pour canette et bouteille) ; pour boîte et téléphone, `faces` : {"avant","arriere","cote","dessus"}. Sans image : `marque` (texte).
- `mouvement` : `orbite` (défaut), `tour` (tour complet, `tours` pour en faire plusieurs), `revelation`, `balancier`, `fixe`.
- `taille` [largeur, hauteur, profondeur] pour boîte et téléphone.

Choisir la forme la plus proche du produit et le dire. Autre forme (chaussure, meuble…) : utiliser `image` avec `incline`, en précisant que ce n'est pas de la 3D complète. Une boîte avec une seule photo montre des côtés unis : demander les photos des autres faces si utile.
