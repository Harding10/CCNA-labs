**Niveau de difficulté : Junior**

# TP — Gestion device-based : préparer une configuration locale

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Distinguer une configuration appliquée directement sur un équipement d’une gestion centralisée.
- Lire un extrait IOS, repérer les écarts et produire une configuration minimale sûre.
- Vérifier les changements avant toute application.

## Prérequis
Adressage IPv4, VLAN, interface IOS et notions de configuration running/startup. Aucun équipement réel requis.

## Matériel et données
Éditeur de texte et terminal; les extraits ci-dessous sont des données fictives. Ne pas coller de configuration sur un routeur de production.

## Étapes
1. Enregistrez l’état observé : `show running-config` simulé — `hostname R1`, `interface GigabitEthernet0/0`, `ip address 192.0.2.1 255.255.255.0`, `no shutdown`.
2. Besoin : nommer l’équipement `R1-LAB` et ajouter une interface LAN `G0/1`, adresse `198.51.100.1/24`, administrativement active. Laissez `G0/0` inchangée.
3. Écrivez le plan de changement avant la configuration : commandes à ajouter, commandes à ne pas toucher, précontrôles et possibilité de retour arrière.
4. Rédigez le bloc IOS de laboratoire :
   ```text
   configure terminal
   hostname R1-LAB
   interface GigabitEthernet0/1
    description LAN-LAB
    ip address 198.51.100.1 255.255.255.0
    no shutdown
   end
   ```
5. Simulez l’application en annotant l’état attendu. Ne sauvegardez pas (`copy running-config startup-config`) tant que les contrôles ne sont pas concluants.
6. Préparez le retour arrière : retirer l’adresse et la description de `G0/1`, puis remettre le nom `R1` si le test est rejeté.

## Validation / résultat attendu
Le plan ne modifie pas `G0/0`; l’adresse `198.51.100.1/24` est unique dans le scénario; `G0/1` est active. Dans un simulateur, `show ip interface brief` doit refléter l’état attendu et `show running-config` le nom et la description. Le contrôle est documentaire si aucun simulateur IOS n’est disponible.

## Livrable
Un plan de changement, le bloc de commandes, une checklist de vérification et le plan de retour arrière.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Une petite agence demande une modification locale de R1 : identifier le changement autorisé, le vérifier puis savoir l’annuler.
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
- **Étapes :** Appliquez le bloc IOS local proposé dans la leçon à R1 G0/1; comparez avant/après `show running-config` et `show ip interface brief`, sans toucher à G0/0.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : R1-LAB et G0/1 `up/up` avec 198.51.100.1; si l’interface est down, vérifiez le câblage et `no shutdown`. Retour : `default interface g0/1`, puis `hostname R1`; ne sauvegardez pas.
