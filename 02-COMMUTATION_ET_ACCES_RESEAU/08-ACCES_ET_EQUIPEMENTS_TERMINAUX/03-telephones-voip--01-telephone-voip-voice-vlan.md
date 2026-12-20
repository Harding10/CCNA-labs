**Niveau de difficulté : Intermédiaire**

# Préparer un port access pour téléphone IP et PC

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Scénario et objectif

Un téléphone IP et un PC partagent un port de commutateur. Préparez le
port pour un VLAN de données et un VLAN voix; observez la configuration
sans raccorder de téléphone ou de réseau téléphonique réel.

## Rappel minimal

Le VLAN access porte le trafic de données non taggé; `switchport voice vlan`
annonce le VLAN voix à un téléphone compatible. La commande ne crée ni
service téléphonique, ni alimentation PoE, ni appel.

## Matériel, topologie et adressage

Packet Tracer ou GNS3 avec un switch Cisco simulé et un VPCS (représentant
le PC). Affectez Gi0/5 au poste de test, VLAN data 10 et VLAN voix 20.
Raccordez uniquement le VPCS au port; téléphone non simulé. Maquette isolée.

Dans Packet Tracer, utilisez un PC et configurez-le via **Desktop > IP
Configuration**; les commandes `ip` sont propres aux VPCS de GNS3.

## Étapes

1. Créez les VLAN :
   ```ios
   SW1(config)# vlan 10
   SW1(config-vlan)# name DATA
   SW1(config)# vlan 20
   SW1(config-vlan)# name VOICE
   ```
2. Configurez le port de laboratoire :
   ```ios
   SW1(config)# interface gi0/5
   SW1(config-if)# switchport mode access
   SW1(config-if)# switchport access vlan 10
   SW1(config-if)# switchport voice vlan 20
   SW1(config-if)# no shutdown
   SW1# show interfaces gi0/5 switchport
   SW1# show vlan brief
   ```
   Si l’image IOSvL2 ne reconnaît pas la commande voice, consignez
   « commande non prise en charge » et ne remplacez pas par une commande
   approximative.
3. Connectez le VPCS à Gi0/5, configurez `ip 192.0.2.10/24`, puis vérifiez
   le port avec `show interfaces status` et la table MAC.
4. Relevez ce qui est visible pour le VLAN data et ce qui ne peut pas être
   observé sans téléphone compatible (négociation/tag voix, DHCP voix,
   appels).

## Résultat, preuve et limites

La configuration affiche le VLAN access 10 et, si pris en charge, le VLAN
voix 20. Remettez les sorties de vérification, le modèle/IOS de l’image et
une liste « simulé / non simulé ». Le ping d’un VPCS ne valide pas un appel
VoIP ni un téléphone.

## Dépannage et remise à zéro

Vérifiez la présence des VLAN, le nom de l’interface et la prise en charge
de `show interfaces ... switchport`. Retirez uniquement la configuration
de laboratoire ou restaurez le projet sauvegardé; arrêtez la maquette.
N’utilisez aucun téléphone ou switch de production.
