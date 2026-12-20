**Niveau de difficulté : Junior**

# Connecter un ordinateur sur un port access

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Scénario et objectif

Raccordez deux postes d’un même service au VLAN 10 et vérifiez leur
connectivité locale. Vous devez distinguer l’état du lien, l’affectation du
port et l’adressage IP.

## Rappel minimal

Un port access transporte un seul VLAN non taggé vers un terminal. Les
postes du même VLAN et sous-réseau peuvent communiquer sans routeur.

## Matériel, topologie et adressage

Packet Tracer ou GNS3 avec un switch Cisco simulé et deux PC/VPCS. Topologie
`PC-A — SW1 — PC-B` sur `Gi0/0` et `Gi0/1`. PC-A `192.0.2.10/24`,
PC-B `192.0.2.20/24`; VLAN 10, sans passerelle. Maquette isolée uniquement.

Dans Packet Tracer, utilisez deux PC et configurez-les via **Desktop > IP
Configuration**; les commandes `ip` sont propres aux VPCS de GNS3.

## Étapes

1. Câblez les hôtes et configurez leurs IP (`PC-A> ip 192.0.2.10/24`,
   `PC-B> ip 192.0.2.20/24`; Packet Tracer : Desktop > IP Configuration).
2. Créez et nommez le VLAN, puis configurez les deux ports :
   ```ios
   SW1(config)# vlan 10
   SW1(config-vlan)# name POSTES
   SW1(config)# interface range gi0/0 - 1
   SW1(config-if-range)# switchport mode access
   SW1(config-if-range)# switchport access vlan 10
   SW1(config-if-range)# no shutdown
   SW1# show vlan brief
   SW1# show interfaces status
   ```
3. Lancez `PC-A> ping 192.0.2.20`, puis relevez
   `SW1# show mac address-table dynamic`.
4. Créez VLAN 20 avec `SW1(config)# vlan 20`, déplacez temporairement Gi0/1
   au VLAN 20, relancez le ping, puis réaffectez-le au VLAN 10 et vérifiez le
   retour de la connectivité.

## Résultat, preuve et limites

Le ping réussit lorsque les deux ports appartiennent au VLAN 10, échoue
entre VLAN 10 et VLAN 20 sans routage, puis réussit après restauration.
Remettez les sorties `show vlan brief`, `show interfaces status`, la table
MAC et les trois résultats de ping. Les noms d’interfaces peuvent varier.

## Dépannage et remise à zéro

Vérifiez d’abord l’état du port, puis le VLAN d’accès et le masque. Rétablissez
PC-A et PC-B dans le VLAN 10 et leurs adresses indiquées; contrôlez le ping,
puis arrêtez la maquette. Ne connectez pas de terminal à un réseau réel.
