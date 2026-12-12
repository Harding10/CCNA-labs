# TP 02 — Manipuler du JSON et une API REST locale

## Fiche de TP

- **Niveau :** débutant
- **Durée :** 35 à 50 minutes
- **Scénario :** automatiser la lecture et la mise à jour d’un inventaire
  fictif sans contacter une API externe.
- **Prérequis :** Python 3, terminal, notions de base sur JSON et HTTP.
- **Matériel :** uniquement Python standard. Le serveur écoute sur
  `127.0.0.1`, l’interface de boucle locale.

## Manipulation

1. Validez l’exemple de données fourni :

   ```bash
   python3 -m json.tool equipement.json
   ```

   Modifiez temporairement une virgule ou remplacez un guillemet double par
   un guillemet simple, relancez la validation, observez l’erreur, puis
   restaurez le fichier.
2. Lancez les tests d’intégration locaux :

   ```bash
   python3 api_locale.py --self-test
   ```

   Ils démarrent un serveur temporaire sur une adresse de boucle locale et un
   port éphémère, exercent les méthodes HTTP, vérifient les réponses et
   s’arrêtent automatiquement. Toutes les assertions doivent réussir.
3. Pour manipuler l’API à la main, démarrez le serveur :

   ```bash
   python3 api_locale.py --serve
   ```

   Dans un second terminal, essayez :

   ```bash
   curl -i http://127.0.0.1:8765/api/devices
   curl -i http://127.0.0.1:8765/api/devices/sw-01
   curl -i -X PATCH -H 'Content-Type: application/json' \
     -d '{"etat":"maintenance"}' \
     http://127.0.0.1:8765/api/devices/sw-01
   curl -i http://127.0.0.1:8765/api/devices/sw-01
   ```

   `curl` est facultatif : le test d’intégration couvre les mêmes opérations.
   Arrêtez le serveur avec `Ctrl-C`.
4. Essayez un identifiant absent (`/api/devices/inconnu`) et une requête JSON
   invalide. Relevez les statuts HTTP.

## Assertions et correction

La correction complète et exécutable est `api_locale.py`. Les tests intégrés
assertent le résultat des opérations suivantes :

| Action | Résultat attendu |
|---|---|
| GET collection et équipement | `200`, JSON |
| POST nouvel équipement | `201`, équipement créé |
| PUT remplacement | `200`, nouvelle représentation |
| PATCH partiel | `200`, champ modifié, autres champs conservés |
| DELETE équipement | `204`, ressource absente ensuite |
| GET identifiant absent | `404` |

Une charge JSON invalide ou une ressource invalide produit une erreur `400`.
Le serveur ne fournit qu’un inventaire fictif en mémoire ; un redémarrage
remet les données initiales.

## Mini-correspondance après observation

- Le **statut** indique le résultat ; les **en-têtes** donnent des
  métadonnées ; le **corps** transporte ici le JSON.
- **GET** lit, **POST** crée, **PUT** remplace, **PATCH** modifie une partie,
  **DELETE** supprime.
- `200`, `201` et `204` indiquent des succès possibles ; `400` une requête
  invalide ; `404` une ressource absente.
- Le JSON exige des guillemets doubles, des virgules entre éléments et aucune
  virgule finale.

L’API de démonstration ne demande aucun jeton. Dans un vrai projet, ne
conservez pas de secret dans le code, Git, l’historique de terminal ou les
journaux ; utilisez un coffre ou une variable d’environnement et les droits
minimaux.

## Nettoyage

Interrompez le serveur avec `Ctrl-C`. Les modifications sont en mémoire et
disparaissent à l’arrêt. Le mode `--self-test` ferme son serveur
automatiquement.
