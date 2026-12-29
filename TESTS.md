# Résultats des tests (28 décembre 2026, Linux, 1 cœur)

`python tests/test.py --ancien <dossier v2>` : **22 tests, 22 réussis**.

- Compatibilité (5) : aperçus identiques à la v2 pour tous les anciens types de scène (9:16 et 16:9) ; vidéo de l'exemple identique image par image ; audio identique.
- Contrôle qualité (9) : durée, fichier, type, champ, palette, scènes, voix absente, voix trop longue, texte hors cadre.
- Calage (3) et storyboard (1).
- Rendu (4) : 3D avec voix en 9:16 et 16:9, mouvement réel, effets atténués sous la voix.

Vérifications à l'œil : quatre objets 3D avec images plaquées, cinq typographies (flou exclu), transitions de la publicité d'exemple, calage sur une voix de synthèse française (coupures placées entre les phrases).

Non testé : voix ElevenLabs ou humaine avec la v3, typo `audio` à l'œil, Windows et macOS, installation dans un compte Claude, conversation complète avec un autre modèle.
