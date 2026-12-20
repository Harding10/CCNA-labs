**Niveau de difficulté : Intermédiaire**

# TP — Configurer un point d’accès autonome

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Un AP autonome dessert un réseau client isolé; valider le chemin VLAN/IP sans simuler l’interface radio.

## Objectifs

- Configurer un AP autonome avec SSID, sécurité et adressage client.
- Relier l’AP à un commutateur et un service DHCP.
- Vérifier l’association et la connectivité de bout en bout.

## Prérequis

Notions de VLAN, DHCP, passerelle, WPA2/WPA3. Utiliser Packet Tracer/GNS3 ou un AP de laboratoire isolé dont vous êtes administrateur. N’utiliser que des identifiants fictifs et une clé de laboratoire.

## Topologie et configuration

`AP1` (autonome) — trunk vers `SW1` — `R1`/passerelle et DHCP. VLAN 20, réseau `192.168.20.0/24`, passerelle `192.168.20.1`, AP `192.168.20.2`, pool client `.100-.150`. SSID `LAB-AUTONOME`; clé WPA2-PSK ou WPA3 de test selon compatibilité.

## Étapes

1. Créer VLAN 20 sur le commutateur. Configurer le port AP en trunk si le modèle sépare trafic de gestion et trafic client; autoriser VLAN 20. Sur un modèle monovLAN, utiliser le port prévu par le simulateur.
2. Attribuer à l’AP l’adresse `192.168.20.2/24` et la passerelle `192.168.20.1`.
3. Créer le SSID `LAB-AUTONOME`, l’associer au VLAN 20 et activer WPA2-AES ou WPA3. Éviter WEP et les réseaux ouverts.
4. Configurer sur R1 le pool DHCP VLAN 20, exclure `.1-.20`, définir la passerelle `.1` et un DNS de laboratoire.
5. Associer un client de test au SSID avec la clé prévue. En simulateur, sélectionner le profil sans révéler la clé dans la capture.
6. Enregistrer la configuration de l’AP, du commutateur et du routeur.

## Vérification et résultats attendus

Le client s’associe au SSID et reçoit une adresse de `.100` à `.150`, masque `/24`, passerelle `.1`. Le ping vers `192.168.20.1` réussit. Vérifier aussi l’état du port trunk/VLAN et l’adresse de gestion de l’AP. Une association sans adresse DHCP indique un problème de VLAN, de trunk ou de pool à isoler.

## Livrable

Remettre le schéma, les extraits de configuration expurgés de toute clé, le bail DHCP et les résultats de ping.

## Atelier pratique GNS3 — Valider l’architecture d’un AP autonome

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

**Manipulation :**

Pour l’émulation filaire, séparer gestion VLAN10 et clients VLAN20 sur le trunk; l’IOSv du lab ne configure pas le SSID ni la radio.

```text
SW1(config)# vlan 20
SW1(config)# interface gi0/1
SW1(config-if)# switchport access vlan 20
SW1(config)# interface gi0/2
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,20
R1(config)# interface g0/0
R1(config-if)# no ip address
R1(config)# interface g0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 192.0.2.1 255.255.255.0
R1(config)# interface g0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 198.51.100.1 255.255.255.0
PC1> ip 192.0.2.10/24 192.0.2.1
PC2> ip 198.51.100.20/24 198.51.100.1
```
Configurer réellement SSID/sécurité dans le simulateur AP compatible ou sur matériel isolé; ne pas présenter cette maquette comme radio.

**Vérification et résultat attendu :**

```text
SW1# show vlan brief
SW1# show interfaces trunk
R1# show ip interface brief
PC1> ping 192.0.2.1
```

La maquette confirme le transport filaire jusqu’à la passerelle; association et sécurité radio doivent être validées sur l’outil/AP correspondant, pas GNS3.

**Dépannage et remise à zéro :** Si client simulé n’obtient pas IP, vérifier VLAN/trunk/DHCP du chemin câblé; consigner séparément les paramètres AP. Restaurer configuration de maquette.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
