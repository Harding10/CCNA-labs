**Niveau de difficulté : Intermédiaire**

# Énoncé — Déployer un WLAN de formation multi-VLAN

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Déployer deux VLAN de service avec clients distincts, puis rendre compte de la frontière entre simulation et RF.

## Objectifs

- Concevoir un accès Wi-Fi de formation avec segmentation utilisateur/gestion.
- Configurer AP, commutateur, passerelle et DHCP dans une maquette.
- Valider association, adressage et connectivité sans exposer de secrets.

## Prérequis

VLAN, trunk 802.1Q, IPv4 `/24`, DHCP, WLAN et sécurité WPA2-AES/WPA3. Packet Tracer/GNS3 est recommandé; un AP physique ne peut être utilisé que dans un laboratoire isolé et autorisé. Aucun test sur un WLAN tiers.

## Topologie / plan

Construire `2 clients Wi-Fi — AP1 — SW1 — R1`. R1 ou le switch de couche 3
fournit les passerelles; le routeur de l’atelier GNS3 fournit aussi DHCP.

| Usage | VLAN | Réseau / passerelle | Adressage |
|---|---:|---|---|
| Gestion AP | 10 | `192.168.10.0/24`, `.1` | AP `.2` statique |
| Clients | 20 | `192.168.20.0/24`, `.1` | DHCP `.100-.150` |

SSID `FORMATION-LAB`, WPA2-AES ou WPA3. Employer une clé fictive robuste hors livrable.

## Étapes

1. Créer le schéma et étiqueter interfaces, VLAN, passerelles et liens trunk/access.
2. Configurer les VLAN 10 et 20 ainsi que les trunks nécessaires; limiter les VLAN autorisés à ceux du scénario.
3. Configurer les passerelles VLAN 10/20 sur un routeur-on-a-stick ou un switch
   de couche 3, puis le pool DHCP sur la passerelle du VLAN 20. Exclure
   `.1-.99` et `.151-.254` afin que les baux restent dans `.100-.150`.
4. Attribuer à l’AP l’adresse de gestion `192.168.10.2/24`, passerelle `.10.1`. Créer le SSID et l’associer au VLAN 20.
5. Connecter les deux clients; relever leur bail, masque, passerelle et état d’association.
6. Vérifier ping de chaque client vers `192.168.20.1`, puis vers l’autre client si la politique de la maquette l’autorise.
7. Sauvegarder le projet et rédiger un court plan de dépannage; ne pas joindre la clé ni un export contenant un secret.

## Vérification / résultats attendus

Les clients reçoivent des adresses distinctes `.100-.150/24`, atteignent la passerelle `.20.1` et ne reçoivent pas d’adresse du VLAN de gestion. Les trunks transportent uniquement les VLAN requis. En cas d’échec, vérifier association → VLAN → DHCP → passerelle, dans cet ordre.

## Livrable

Fournir le fichier de simulation, un schéma final, configurations expurgées, tableau des baux et résultats de tests. Noter les écarts entre modèle simulé et équipement réel.

## Atelier pratique GNS3 — Réaliser l’émulation filaire du WLAN multiservice

**Limite de simulation Wi-Fi :** GNS3 avec IOSv/IOSvL2 ne fournit pas de nœud radio/AP/WLC générique et ne simule ni RF, ni RSSI, ni association. Cet atelier utilise uniquement des VPCS câblés pour valider le transport Ethernet/IP; les comportements radio mentionnés se vérifient dans Packet Tracer compatible ou sur du matériel autorisé.

**Mise en place :** Dans un projet isolé, ajouter R1 (IOSv), SW1 (IOSvL2) et
PC1/PC2 (VPCS); relier SW1 Gi0/0–PC1, Gi0/1–PC2 et Gi0/2–R1 Gi0/0. Adapter
les noms aux interfaces de l’image. Les VPCS sont des clients filaires déjà
associés; GNS3 ne valide pas SSID, WPA ou association radio.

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
SW1(config)# interface vlan 10
SW1(config-if)# ip address 192.168.10.2 255.255.255.0
SW1(config-if)# no shutdown
SW1(config)# ip default-gateway 192.168.10.1
PC1> ip 192.168.10.10/24 192.168.10.1
PC2> ip 192.168.10.20/24 192.168.10.1
```

**Manipulation :**

Pour passer à la topologie de l’énoncé, placez les clients en VLAN 20, gardez
VLAN 10 pour la gestion de SW1 et remplacez l’adresse IP portée directement
par Gi0/0 par deux sous-interfaces 802.1Q.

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
Pour tester SSID/WPA/association, transférer le scénario à Packet Tracer compatible ou à un AP physique isolé.

**Vérification et résultat attendu :**

```text
SW1# show vlan brief
SW1# show interfaces trunk
R1# show ip interface brief
PC1> ping 192.168.20.1
```

Les clients VLAN20 obtiennent leur bail DHCP et atteignent la passerelle
`192.168.20.1`; la gestion SW1 reste sur VLAN10. Cette validation filaire ne
prouve pas l’association Wi-Fi.

**Dépannage et remise à zéro :** Vérifiez VLAN, ports access, trunk, sous-
interfaces, SVI de gestion et pool DHCP. Retirez les VLAN/sous-interfaces de
lab après validation; ne saisissez pas de clé Wi-Fi réelle.
