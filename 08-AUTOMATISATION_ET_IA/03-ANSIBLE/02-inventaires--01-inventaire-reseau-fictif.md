**Niveau de difficulté : Junior**

# TP — Inventaires Ansible : structurer un parc fictif

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Construire un inventaire groupé par rôle/site et utiliser des variables de groupe.
- Repérer les informations qui ne doivent pas être stockées en clair dans l’inventaire.
- Limiter explicitement le périmètre à `localhost`.

## Prérequis
Notions de YAML/INI et groupes Ansible. Aucun accès SSH ou appareil réel.

## Matériel et données
Ansible facultatif, éditeur, inventaire de simulation ci-dessous. Les adresses `192.0.2.0/24` sont réservées à la documentation.

## Étapes
1. Créez `inventaire.ini` :
   ```ini
   [routeurs_simules]
   R1 ansible_host=192.0.2.11 role=distribution site=PARIS
   R2 ansible_host=192.0.2.12 role=distribution site=LYON
   [commutateurs_simules]
   SW1 ansible_host=192.0.2.21 role=acces site=PARIS
   [reseau_simule:children]
   routeurs_simules
   commutateurs_simules
   ```
2. Ajoutez `group_vars/reseau_simule.yml` avec des paramètres non sensibles (`ntp_server: 192.0.2.100`, `dns_domain: lab.example`).
3. N’ajoutez aucun mot de passe, clé privée ou jeton. Pour un vrai parc, les secrets seraient fournis via un coffre adapté, jamais commités.
4. Si Ansible est installé, validez uniquement l’inventaire : `ansible-inventory -i inventaire.ini --graph` et `--list`. Ne lancez pas de play sur les noms simulés.
5. Vérifiez que le groupe parent contient trois hôtes, avec deux routeurs et un commutateur; repérez le rôle et le site de chaque hôte.
6. Transformez le même inventaire pour l’exercice sans réseau en remplaçant le contenu par un groupe `lab` avec `localhost ansible_connection=local`; ne mélangez pas les cibles fictives et d’exécution.

## Validation / résultat attendu
Le graphe est cohérent, les groupes enfants totalisent trois hôtes, aucune donnée secrète n’est présente et la cible d’un play d’exercice est distincte du parc fictif.

## Livrable
Inventaire INI, variables de groupe, graphe ou vérification manuelle et note de gestion sûre des secrets.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Un inventaire fictif de trois appareils doit être organisé par rôle/site, sans lancer de connexion vers eux.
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
- **Étapes :** Dans GNS3, reliez VPCS-A à R1 IOSv et configurez 192.0.2.1/24; relevez le nom et l’adresse à l’aide de `show running-config | include hostname` et `show ip interface brief`. Comparez ces faits à l’inventaire fictif. Exécutez seulement `ansible-inventory -i inventaire.ini --graph` et `--list`; ne lancez pas de play sur les hôtes documentaires.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : graphe avec deux routeurs et un commutateur fictifs, sans accès SSH; les données ne constituent pas une découverte automatique. En cas de graphe incohérent, corrigez groupes/enfants/variables. Aucun changement IOS à annuler; retirez toute adresse de test si elle a été ajoutée.
