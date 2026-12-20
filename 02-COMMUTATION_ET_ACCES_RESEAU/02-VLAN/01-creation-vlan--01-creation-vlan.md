**Niveau de difficulté : Junior**

# Créer et nommer des VLAN

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Objectifs pédagogiques

Réaliser les opérations propres à la notion de ce dossier, expliquer les décisions de commutation/routage et interpréter les preuves observées.

## Prérequis et sécurité

Connaître Ethernet, IPv4 et la navigation IOS utiles au thème. Travailler exclusivement dans Packet Tracer, GNS3 ou une maquette isolée; ne pas relier l’exercice à Internet ou à un réseau de production. Les noms d’interfaces et certaines commandes varient selon le modèle; vérifier leur disponibilité avant usage.

## Topologie et adressage

S1, Fa0/1 et Fa0/2; VLAN 10 ADMIN et VLAN 20 ATELIER; deux hôtes facultatifs.

## Configuration de départ

`vlan 10`, `name ADMIN`, `vlan 20`, `name ATELIER`; sauvegarde facultative.

## Manipulations

1. Relever `show vlan brief`.
2. Créer les VLAN et noms.
3. Comparer la liste avant/après.
4. Afficher `show running-config` et repérer les sections VLAN; noter qu’un VLAN n’est pas du routage inter-VLAN.

## Vérification et résultats attendus

La liste montre VLAN 10/20 actifs et nommés; aucune interface L3 n’est créée par ces commandes.

## Livrable

Configuration utile, extrait `show vlan brief` et schéma des domaines de broadcast.

## Atelier pratique GNS3 — Créer et nommer des VLAN


**Scénario :** Un administrateur crée les VLAN 10 (ADMIN) et 20 (ATELIER), affecte un poste à chacun et confirme que la segmentation L2 n’effectue pas de routage.

### Topologie et mise en place

1. Ajoutez `PC-A (VPCS) — SW1 (IOSvL2) — PC-B (VPCS)`; branchez PC-A sur `Gi0/0` et PC-B sur `Gi0/1`. Vérifiez les ports avec `show interfaces status`.
2. Attribuez PC-A `192.0.2.10/24` et PC-B `192.0.2.20/24` sans passerelle; le test entre VLANs doit échouer sans routeur.

### Configuration IOS / VPCS

```ios
SW1# configure terminal
SW1(config)# vlan 10
SW1(config-vlan)# name ADMIN
SW1(config-vlan)# exit
SW1(config)# vlan 20
SW1(config-vlan)# name ATELIER
SW1(config-vlan)# exit
SW1(config)# interface gi0/0
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 10
SW1(config)# interface gi0/1
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 20
SW1(config-if)# end
```

`show vlan brief` doit lister les VLAN 10/20 avec ports attendus. PC-A vers PC-B échoue normalement car ils sont dans deux domaines L2 et aucun routage n’est configuré.

### Dépannage et remise à zéro

Si un port est absent du VLAN, vérifiez son mode et `show vlan brief`. Pour rétablir, replacez les ports dans le VLAN initial ou restaurez le projet; n’activez pas de routage si l’objectif est de constater l’isolation.
