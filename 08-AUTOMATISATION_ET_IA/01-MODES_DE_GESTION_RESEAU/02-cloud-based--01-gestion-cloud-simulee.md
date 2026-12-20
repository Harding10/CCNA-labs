**Niveau de difficulté : Junior**

# TP — Gestion cloud-based avec un inventaire fictif

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Expliquer la gestion réseau cloud-based et ses dépendances (connectivité, identité, service).
- Exploiter un inventaire local simulant un tableau de bord multi-sites.
- Définir les contrôles de disponibilité et de conformité sans contacter de service externe.

## Prérequis
Connaître VLAN, SSID et notion de contrôleur. Bases de JSON utiles. Le TP ne demande aucun compte cloud, jeton ni accès Internet.

## Matériel et données
Éditeur, Python 3 facultatif, et ce jeu de données fictif :
```json
{"sites":[{"nom":"PARIS-LAB","ssid":"CCNA-LAB","vlan":20,"clients":12,"statut":"en_ligne"},{"nom":"LYON-LAB","ssid":"CCNA-LAB","vlan":20,"clients":0,"statut":"hors_ligne"},{"nom":"BORDEAUX-LAB","ssid":"INVITE","vlan":30,"clients":4,"statut":"en_ligne"}]}
```

## Étapes
1. Copiez le JSON dans `sites.json` et vérifiez sa syntaxe localement (`python3 -m json.tool sites.json`).
2. Formulez la politique : le SSID interne `CCNA-LAB` doit utiliser le VLAN 20; un site hors ligne doit être signalé, pas reconfiguré automatiquement.
3. Faites à la main un tableau par site : état, SSID/VLAN, nombre de clients, action proposée.
4. Classez les anomalies. `LYON-LAB` est une alerte de disponibilité; `BORDEAUX-LAB` est un écart de politique pour l’SSID interne seulement si ce SSID est attendu sur ce site. Notez cette nuance au lieu d’inventer une règle.
5. Écrivez une requête locale facultative pour filtrer les sites hors ligne :
   ```python
   import json
   sites = json.load(open("sites.json", encoding="utf-8"))["sites"]
   for site in sites:
       if site["statut"] != "en_ligne":
           print(site["nom"], site["statut"])
   ```
6. Décrivez les risques d’un modèle cloud (perte de connectivité, contrôle d’accès, dépendance fournisseur) et une procédure de repli locale en lecture seule.

## Validation / résultat attendu
Le JSON est valide; une seule alerte de disponibilité apparaît pour LYON-LAB; le changement de VLAN n’est pas déclenché sans politique explicite. Aucun appel réseau, identifiant ou API réelle n’est utilisé.

## Livrable
`sites.json`, tableau de santé annoté, règles supposées et note de repli/risques.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Une équipe veut comparer un état réseau observé à un inventaire cloud fictif sans accès à un fournisseur ni modification distante.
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
- **Étapes :** Créez dans GNS3 le poste VPCS–R1 IOSv et configurez seulement le lien de test. Utilisez ensuite les données cloud fictives de la leçon comme source de référence; ne prétendez pas qu’IOSv expose une fonction cloud.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : `show ip interface brief` indique G0/0 up/up et le ping local réussit; l’écart d’inventaire reste une donnée à examiner. En cas d’échec, contrôlez l’IP VPCS, le masque et `no shutdown`; effacez les seuls changements de lab.
