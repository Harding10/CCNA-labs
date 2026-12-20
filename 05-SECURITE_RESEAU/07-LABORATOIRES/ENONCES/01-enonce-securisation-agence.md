**Niveau de difficulté : Avancé**

# Énoncé intégrateur : sécuriser une agence CCNA isolée

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Vous préparez une maquette GNS3 d'agence entièrement isolée avec des routeurs/switches IOS et des VPCS ; la mission porte sur « énoncé intégrateur : sécuriser une agence ccna isolée sans accès à un réseau tiers ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Assembler ACL, durcissement L2, authentification d’administration et sauvegarde pour une petite agence fictive, en respectant le moindre privilège.

## Prérequis

VLAN/trunk, IPv4, SSH, ACL, port-security; Packet Tracer/GNS3 exclusivement. Les options de DAI/AAA dépendent des images disponibles.

## Topologie isolée

Un routeur-on-a-stick R1 (G0/0 vers SW1 Fa0/24), un switch, VLAN 10 ADMIN `192.0.2.0/24`, VLAN 20 USERS `198.51.100.0/24`, VLAN 30 SERVERS `203.0.113.0/24`; PC-ADMIN `192.0.2.10`, PC-USER `198.51.100.10`, serveur HTTPS `203.0.113.20`. Les hôtes ont des adresses statiques. SW1 Fa0/1, Fa0/2 et Fa0/3 relient respectivement ces trois hôtes. Maquette host-only sans connexion physique, DHCP externe ou route par défaut réelle.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
! Travail demandé (à réaliser dans la maquette)
! 1. Créer les VLAN 10/20/30 et VLAN parking 999; trunk Fa0/24 limité aux VLAN 10,20,30.
! 2. Fermer Fa0/4-23 et les placer en VLAN 999.
! 3. Sur Fa0/2 (PC-USER), activer port-security: 1 MAC sticky, mode restrict, PortFast.
! 4. Configurer SSH v2 sur R1; seul PC-ADMIN (.10) peut ouvrir une session VTY, sans Telnet.
! 5. Autoriser PC-USER vers le seul service TCP/443 de 203.0.113.20; refuser les autres
!    flux initiés par USERS. PC-ADMIN conserve l’accès d’administration SSH à R1.
! 6. Enregistrer la configuration de la maquette dans un fichier local ou un dépôt isolé.
! 7. Ne jamais lancer d’attaque, scan, flood ou test hors simulateur.
```

## Validation

```text
! Valider les tests autorisés suivants
show vlan brief
show interfaces trunk
show port-security
show ip access-lists
show ip ssh
show running-config | section line vty
! Tests: HTTPS de PC-USER vers .20 accepté; autres flux USERS refusés;
! SSH PC-ADMIN vers R1 accepté; SSH PC-USER et Telnet refusés.
```

### Résultats attendus

Le trunk transporte uniquement VLAN attendus; les ports inutilisés ne transmettent pas; seule la MAC prévue est admise; SSH depuis ADMIN fonctionne et autres sources sont bloquées; la matrice ACL est respectée; la sauvegarde existe et est vérifiable. Aucun résultat de trafic offensif n’est requis.

## Livrable

À rendre: fichier Packet Tracer/GNS3, schéma, plan IP/VLAN, configurations expurgées, matrice de flux, preuves show/tests, procédures de retour arrière et liste des limites de fonctionnalités.

## Dépannage et remise à zéro

Comparez les adresses et passerelles VPCS au plan d'adressage, puis vérifiez les états avec les commandes `show` indiquées dans la correction. N'appliquez aucune modification à un équipement hors du projet GNS3. Pour effacer la configuration de l'exercice, restaurez le snapshot ou redémarrez les nœuds sans sauvegarder leurs changements.
