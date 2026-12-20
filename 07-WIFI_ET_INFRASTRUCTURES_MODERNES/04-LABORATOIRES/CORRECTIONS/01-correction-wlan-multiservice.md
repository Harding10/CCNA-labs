**Niveau de difficulté : Intermédiaire**

# Correction — Déployer un WLAN de formation multi-VLAN

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Deux clients doivent recevoir une adresse du VLAN20 tout en gardant la gestion AP dans VLAN10.

## Objectifs

- Reproduire et vérifier la solution de l’énoncé `ENONCES/01-enonce-wlan-multiservice.md`.
- Comprendre l’association entre SSID, VLAN client et relais de gestion de l’AP.
- Comparer les résultats attendus à la maquette Packet Tracer/GNS3.

## Prérequis

L’énoncé correspondant, les bases VLAN/trunk, DHCP et IPv4. Cette correction est une référence de logique; les commandes exactes varient selon le routeur, commutateur et AP simulés. Utiliser une maquette isolée, pas un réseau en production.

## Topologie/configuration de référence

`Client1/Client2 — AP1 — SW1 — R1`. VLAN 10 gestion `192.168.10.0/24`, AP `.2`, passerelle `.1`; VLAN 20 clients `192.168.20.0/24`, passerelle `.1`, pool `.100-.150`. Le lien SW1-R1 est trunk VLAN 10,20; le port AP transporte le VLAN 10 de gestion et le VLAN 20 client selon les capacités du modèle. En mode point d’accès simple, utiliser les ports/mécanismes correspondants au simulateur.

## Étapes de correction

1. Créer VLAN 10 et 20 sur SW1. Vérifier leur état actif et que les ports d’accès sont affectés selon le rôle.
2. Configurer le trunk vers R1 et autoriser explicitement 10,20. Vérifier l’encapsulation/état trunk selon la plateforme.
3. Sur R1, créer les interfaces logiques VLAN 10 (`192.168.10.1/24`) et VLAN
   20 (`192.168.20.1/24`). Exclure `.1-.99` et `.151-.254` du pool VLAN 20,
   afin de réserver les baux `.100-.150`, puis annoncer `.20.1` comme passerelle.
4. Régler la gestion AP sur `192.168.10.2/24`, passerelle `.10.1`; créer `FORMATION-LAB`, activer WPA2-AES/WPA3 et mapper le SSID au VLAN 20.
5. Connecter deux clients et renouveler leurs baux. Relever les adresses attribuées; effectuer `ping` vers `.20.1`.
6. En cas d’échec, localiser le point de rupture : association et sécurité, VLAN sur le port AP, trunk, interface R1, puis pool DHCP. Restaurer ensuite l’état nominal.

## Vérification et résultats attendus

Chaque client obtient une adresse différente comprise entre `192.168.20.100` et `.150`, masque `/24`, passerelle `.20.1`; les deux pings vers la passerelle réussissent. L’AP reste joignable en gestion depuis VLAN 10; aucun client n’est adressé dans ce VLAN.

## Livrable

Rendre le projet de simulation, la table de vérification (composant, état attendu, preuve) et les écarts constatés. Masquer les clés Wi-Fi et tout identifiant personnel.

## Atelier pratique GNS3 — Corriger un WLAN multiservice en couche filaire

**Limite de simulation Wi-Fi :** GNS3 avec IOSv/IOSvL2 et VPCS ne simule ni
association, ni WPA, ni RF. Les VPCS représentent ici des clients déjà associés;
la partie radio reste à valider dans Packet Tracer ou sur un AP autorisé.

**Mise en place :** Dans un projet isolé, ajouter R1 (IOSv), SW1 (IOSvL2) et PC1/PC2 (VPCS); relier SW1 Gi0/0–PC1, Gi0/1–PC2, Gi0/2–R1 Gi0/0. Adapter les noms aux interfaces disponibles de l’image. Dans la console IOS de SW1, créer VLAN10 et affecter les trois ports en accès; sur R1, adresser Gi0/0. Dans les consoles VPCS, configurer les adresses ci-dessous.

```text
SW1# configure terminal
SW1(config)# vlan 10
SW1(config-vlan)# name LAB
SW1(config-vlan)# exit
SW1(config)# interface range gi0/0 - 2
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 10
SW1(config-if-range)# no shutdown
SW1(config)# end
R1# configure terminal
R1(config)# interface g0/0
R1(config-if)# ip address 192.168.10.1 255.255.255.0
R1(config-if)# no shutdown
R1(config-if)# end
PC1> ip 192.168.10.10/24 192.168.10.1
PC2> ip 192.168.10.20/24 192.168.10.1
```

**Manipulation :**

Pour passer à la topologie de l’énoncé, placez les deux clients en VLAN 20 et
remplacez le LAN commun par un trunk 802.1Q vers R1. Le VLAN 10 reste réservé à
la gestion de SW1; aucune association radio n’est simulée.

```text
SW1(config)# vlan 20
SW1(config-vlan)# name CLIENTS
SW1(config)# interface range gi0/0 - 1
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 20
SW1(config)# interface gi0/2
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,20
R1(config)# interface g0/0
R1(config-if)# no ip address
R1(config)# interface g0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 192.168.10.1 255.255.255.0
R1(config)# interface g0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 192.168.20.1 255.255.255.0
R1(config)# ip dhcp excluded-address 192.168.20.1 192.168.20.99
R1(config)# ip dhcp excluded-address 192.168.20.151 192.168.20.254
R1(config)# ip dhcp pool WLAN-CLIENTS
R1(dhcp-config)# network 192.168.20.0 255.255.255.0
R1(dhcp-config)# default-router 192.168.20.1
R1(dhcp-config)# end
SW1(config)# interface vlan 10
SW1(config-if)# ip address 192.168.10.2 255.255.255.0
SW1(config-if)# no shutdown
SW1(config)# ip default-gateway 192.168.10.1
PC1> ip dhcp
PC2> ip dhcp
```
Les ports client restent VLAN20; l’AP et le contrôleur radio ne sont pas simulés.

**Vérification et résultat attendu :**

```text
SW1# show vlan brief
SW1# show interfaces trunk
R1# show ip route connected
PC1> ping 192.168.20.1
```

Les deux VPCS reçoivent des adresses distinctes dans `192.168.20.0/24` et
pinguent `192.168.20.1`. Vérifiez aussi l’IP de gestion SW1 `192.168.10.2`,
`show vlan brief`, `show interfaces trunk` et `show ip dhcp binding`. Ce n’est
pas une preuve d’association WLAN.

**Dépannage et remise à zéro :** Vérifiez le port access VLAN 20, le trunk,
les sous-interfaces et le pool DHCP. Retirez les VLAN/sous-interfaces de lab
après validation; ne saisissez pas de clé Wi-Fi réelle.
