**Niveau de difficulté : Avancé**

# Correction commentée : sécurisation d’une agence isolée

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Vous préparez une maquette GNS3 d'agence entièrement isolée avec des routeurs/switches IOS et des VPCS ; la mission porte sur « correction commentée : sécurisation d’une agence isolée sans accès à un réseau tiers ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Comparer une solution défensive cohérente au lab intégrateur et expliquer les vérifications et risques de faux sentiment de sécurité.

## Prérequis

Avoir réalisé l’énoncé `01-enonce-securisation-agence.md`; IOS/Packet Tracer/GNS3. Adapter noms/ports à la maquette, ne pas appliquer à un réseau réel.

## Topologie isolée

Même topologie fictive que l’énoncé: VLAN 10 ADMIN, 20 USERS, 30 SERVERS, tous en blocs documentation et sans uplink externe.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
configure terminal
! SW1: VLAN, ports d’accès, trunk strict et ports inutilisés fermés
vlan 10
 name ADMIN
vlan 20
 name USERS
vlan 30
 name SERVERS
vlan 999
 name PARKING
interface FastEthernet0/1
 description PC-ADMIN
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
interface FastEthernet0/2
 description PC-USER
 switchport mode access
 switchport access vlan 20
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation restrict
 spanning-tree portfast
interface FastEthernet0/3
 description HTTPS-SERVER
 switchport mode access
 switchport access vlan 30
 spanning-tree portfast
interface range FastEthernet0/4 - 23
 description Port-inutilise
 switchport mode access
 switchport access vlan 999
 shutdown
interface FastEthernet0/24
 description Trunk-lab
 switchport mode trunk
 switchport trunk allowed vlan 10,20,30
end
! R1: interfaces 802.1Q, ACL de flux utilisateurs et gestion SSH
configure terminal
hostname R1-LAB
ip domain-name lab.example
username adminlab privilege 15 secret LAB-Admin-ChangeMe
crypto key generate rsa modulus 2048
ip ssh version 2
ip access-list standard MGMT-ONLY
 permit host 192.0.2.10
 deny any
ip access-list extended USERS-TO-SERVERS
 permit tcp 198.51.100.0 0.0.0.255 host 203.0.113.20 eq 443
 deny ip any any log
interface GigabitEthernet0/0
 no shutdown
interface GigabitEthernet0/0.10
 encapsulation dot1Q 10
 ip address 192.0.2.1 255.255.255.0
interface GigabitEthernet0/0.20
 encapsulation dot1Q 20
 ip address 198.51.100.1 255.255.255.0
 ip access-group USERS-TO-SERVERS in
interface GigabitEthernet0/0.30
 encapsulation dot1Q 30
 ip address 203.0.113.1 255.255.255.0
line vty 0 4
 login local
 transport input ssh
 access-class MGMT-ONLY in
 exec-timeout 5 0
end
```

## Validation

```text
show vlan brief
show interfaces trunk
show port-security interface FastEthernet0/2
show ip access-lists USERS-TO-SERVERS
show ip ssh
show running-config | section line vty
! Vérifier HTTPS PC-USER -> serveur .20, un autre flux refusé,
! SSH PC-ADMIN -> R1 autorisé et SSH PC-USER -> R1 refusé.
```

### Résultats attendus

La configuration respecte le moindre privilège pour les services spécifiés. Le refus final est volontaire: ajouter une règle seulement si un besoin (p. ex. DNS ou DHCP) est validé et documenté. Valider d’abord la console, le plan de flux et l’ordre ACL. Port-security n’est pas une authentification utilisateur et une ACL ne remplace pas le chiffrement.

## Livrable

Rendre une comparaison ligne à ligne avec l’énoncé, sorties show et matrice de test. Documenter les ports inutilisés désactivés et VLAN parking choisis. Ne recopier aucune adresse, clé ou mot de passe vers la production.

## Dépannage et remise à zéro

Comparez les adresses et passerelles VPCS au plan d'adressage, puis vérifiez les états avec les commandes `show` indiquées dans la correction. N'appliquez aucune modification à un équipement hors du projet GNS3. Pour effacer la configuration de l'exercice, restaurez le snapshot ou redémarrez les nœuds sans sauvegarder leurs changements.
