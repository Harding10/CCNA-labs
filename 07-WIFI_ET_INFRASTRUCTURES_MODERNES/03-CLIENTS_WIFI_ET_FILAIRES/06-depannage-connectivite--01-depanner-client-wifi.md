**Niveau de difficulté : Intermédiaire**

# TP — Dépanner une connectivité Wi-Fi de bout en bout

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Après une panne de connexion, déterminer si le défaut vient de l’association (hors GNS3) ou du chemin IP simulé.

## Objectifs

- Appliquer une démarche structurée des couches client vers la passerelle.
- Localiser une panne parmi association, DHCP, VLAN et routage.
- Valider la remise en service par des tests reproductibles.

## Prérequis

Connaître association Wi-Fi, IPv4, DHCP, VLAN et ping. Utiliser uniquement une maquette Packet Tracer/GNS3 ou un laboratoire Wi-Fi isolé et autorisé. Ne pas tester un réseau tiers.

## Topologie et état initial

`PC1` — WLAN `LAB-DEPANNAGE` — AP1 — SW1 — R1. VLAN client 90, réseau `192.168.90.0/24`, R1 `192.168.90.1`, DHCP `.100-.150`. Dans une copie, l’enseignant introduit un seul défaut : SSID mal sélectionné, WLAN désactivé, VLAN non autorisé sur le trunk, pool DHCP épuisé/désactivé, ou passerelle incorrecte.

## Étapes

1. Relever le symptôme avant toute modification : SSID/état du client, adresse IP, masque, passerelle, résultat ping.
2. Vérifier l’association et la sécurité du profil autorisé. Si le client n’est pas connecté, corriger SSID ou profil dans la maquette.
3. Vérifier l’adressage client. Une adresse `169.254.x.x` invite à examiner DHCP, VLAN et connectivité filaire de l’AP; ne pas conclure automatiquement à une panne RF.
4. Contrôler sur SW1 le VLAN d’accès/uplink et l’état du trunk, puis sur R1 l’interface passerelle et le pool DHCP. Utiliser les commandes de plateforme (ex. `show vlan brief`, `show interfaces trunk`, `show ip interface brief`, `show ip dhcp binding` si disponibles).
5. Corriger une seule cause à la fois et renouveler le bail. Tester boucle locale, passerelle, puis serveur local selon le périmètre simulé.
6. Restaurer les valeurs de départ dans la copie et rejouer le diagnostic afin de vérifier qu’il identifie le défaut sans changements inutiles.

## Vérification et résultats attendus

À l’état restauré, le client est connecté au SSID voulu, reçoit `.100-.150/24`, la passerelle `.1` répond et les états VLAN/uplink/DHCP sont opérationnels. Le journal de diagnostic indique preuve, hypothèse, correction puis contrôle après changement.

## Livrable

Remettre le schéma, la fiche d’incident horodatée, les commandes/résultats, la cause racine et une mesure préventive. Expurger tout secret.

## Atelier pratique GNS3 — Dépanner par couches avec une maquette filaire

**Limite de simulation Wi-Fi :** GNS3 avec IOSv/IOSvL2 ne fournit pas de nœud radio/AP/WLC générique et ne simule ni RF, ni RSSI, ni association. Cet atelier utilise uniquement des VPCS câblés pour valider le transport Ethernet/IP; les comportements radio mentionnés se vérifient dans Packet Tracer compatible ou sur du matériel autorisé.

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
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
R1(config-if)# end
PC1> ip 192.0.2.10/24 192.0.2.1
PC2> ip 192.0.2.20/24 192.0.2.1
```

**Manipulation :** GNS3 n’émule pas l’association radio. Reproduire de façon fiable le chemin L2/L3 avec PC1 VPCS sur VLAN10, SW1 et R1; pour l’étape radio, utiliser les observations d’un scénario Packet Tracer ou d’un AP autorisé et les distinguer du test GNS3.

**Vérification et résultat attendu :**

```text
PC1> show ip
PC1> ping 192.0.2.1
SW1# show vlan brief
R1# show ip interface brief
```

Ping réussi valide seulement IP; un échec peut être localisé par adresse, port/VLAN et interface, sans attribuer automatiquement la panne à la radio.

**Dépannage et remise à zéro :** Corriger une seule anomalie; vérifier le ping puis remettre le VLAN/port/IP au plan nominal.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
