**Niveau de difficulté : Intermédiaire**

# Segmenter un équipement IoT sur un VLAN dédié

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Scénario et objectif

Un capteur filaire de laboratoire ne doit pas partager le VLAN des postes.
Configurez un VLAN dédié et prouvez l’isolation avec des terminaux IP
simulés; aucun équipement IoT ou réseau réel n’est requis.

## Rappel minimal

Un VLAN sépare les domaines de couche 2. La segmentation ne fournit pas à
elle seule une politique de sécurité complète : le routage inter-VLAN et
les ACL doivent être conçus séparément.

## Matériel, topologie et adressage

Packet Tracer ou GNS3, un switch Cisco simulé et deux VPCS. PC-IOT sur
Gi0/0, `192.0.2.30/24`, VLAN 60; PC-ADMIN sur Gi0/1, `192.0.2.10/24`,
VLAN 10. Aucune passerelle ni connexion externe.

Dans Packet Tracer, utilisez deux PC et configurez-les via **Desktop > IP
Configuration**; les commandes VPCS des étapes concernent GNS3.

## Étapes

1. Créez les VLAN et configurez les ports :
   ```ios
   SW1(config)# vlan 10
   SW1(config-vlan)# name ADMIN
   SW1(config)# vlan 60
   SW1(config-vlan)# name IOT-LAB
   SW1(config)# interface gi0/0
   SW1(config-if)# switchport mode access
   SW1(config-if)# switchport access vlan 60
   SW1(config)# interface gi0/1
   SW1(config-if)# switchport mode access
   SW1(config-if)# switchport access vlan 10
   SW1(config-if)# no shutdown
   SW1# show vlan brief
   ```
2. Configurez les VPCS (`ip 192.0.2.30/24` et `ip 192.0.2.10/24`) et
   lancez un ping entre eux. Relevez l’échec attendu sans routage.
3. Rebranchez temporairement PC-ADMIN sur le VLAN 60, vérifiez le ping,
   puis restaurez Gi0/1 au VLAN 10.
4. Relevez la table avec `show mac address-table dynamic` et distinguez
   l’observation de segmentation de toute inspection de protocole IoT.

## Résultat, preuve et limites

Le ping échoue entre VLAN 10 et VLAN 60, réussit temporairement dans le
même VLAN, puis échoue de nouveau après restauration. Remettez la table
VLAN, la table MAC et les résultats des tests. VPCS ne simule ni capteur,
ni protocole IoT, ni politique de sécurité de l’application.

## Dépannage et remise à zéro

Vérifiez VLAN, ports, IP et câbles virtuels. Rétablissez Gi0/0 en VLAN 60
et Gi0/1 en VLAN 10, puis arrêtez la maquette. Ne raccordez pas d’IoT ou
de switch de production.
