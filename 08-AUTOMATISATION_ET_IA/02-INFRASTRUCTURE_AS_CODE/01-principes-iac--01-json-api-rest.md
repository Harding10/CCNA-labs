**Niveau de difficulté : Intermédiaire**

# TP 02 — Manipuler du JSON et une API REST locale

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Fiche de TP

- **Durée :** 35 à 50 minutes
- **Scénario :** automatiser la lecture et la mise à jour d’un inventaire
  fictif sans contacter une API externe.
- **Prérequis :** Python 3, terminal, notions de base sur JSON et HTTP.
- **Matériel :** uniquement Python standard. Le serveur écoute sur
  `127.0.0.1`, l’interface de boucle locale.

## Manipulation

Exécutez les commandes depuis le dossier `02-INFRASTRUCTURE_AS_CODE`; les
fichiers `equipement.json` et `api_locale.py` se trouvent à côté de cette
fiche.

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

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Un inventaire de laboratoire doit être lu et modifié par l’API REST locale documentée, tandis que GNS3 fournit une observation IOS indépendante.
- **Topologie :** dans GNS3, créez `VPCS-A — R1 (IOSv)`. Reliez le VPCS à `G0/0` et choisissez `192.0.2.0/24` (documentation). Sur R1 :
  ```text
  configure terminal
  hostname R1
  interface GigabitEthernet0/0
   ip address 192.0.2.1 255.255.255.0
   no shutdown
  end
  ```
  Sur VPCS-A : `ip 192.0.2.10/24 192.0.2.1`. Vérifiez avant l’activité : `show ip interface brief` doit afficher G0/0 `up/up`, puis `ping 192.0.2.1` doit répondre.
- **Étapes :** Dans GNS3, câblez VPCS-A–R1 IOSv et configurez une IP de documentation. Vérifiez avec `show ip interface brief`; en terminal local, suivez exactement les étapes existantes : `python3 -m json.tool equipement.json`, `python3 api_locale.py --self-test`, puis les appels `curl` documentés sur `127.0.0.1:8765`. Cette API ne configure pas IOS.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : le self-test réussit, GET retourne JSON, PATCH renvoie 200 et le champ demandé change; l’état IOS reste identique. Un 404 est attendu pour un identifiant absent. Arrêtez `--serve` par Ctrl-C; données en mémoire réinitialisées au redémarrage.
