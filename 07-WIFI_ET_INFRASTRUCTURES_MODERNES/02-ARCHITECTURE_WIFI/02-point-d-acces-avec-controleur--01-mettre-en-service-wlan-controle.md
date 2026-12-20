**Niveau de difficulté : Avancé**

# TP — Mettre en service un WLAN avec contrôleur

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Un AP géré doit pouvoir joindre son contrôleur et placer les clients dans le VLAN prévu; simuler uniquement ce chemin IP.

## Objectifs

- Définir un WLAN centralisé sur un contrôleur.
- Associer SSID, sécurité et VLAN de client.
- Vérifier l’état du WLAN et d’un client.

## Prérequis

Comprendre WLAN, AP léger, VLAN, DHCP et plan de gestion. Utiliser une maquette Packet Tracer/GNS3 ou un contrôleur/AP dans un laboratoire isolé autorisé. Les commandes varient selon le modèle; les valeurs ci-dessous sont le résultat fonctionnel attendu, pas une syntaxe universelle.

## Topologie et plan

`WLC1` et AP léger `AP-LAB` sont dans le réseau de gestion `192.168.10.0/24`; passerelle `.1`, WLC `.10`, AP `.20`. Le WLAN `FORMATION` dessert VLAN 30, réseau client `192.168.30.0/24`, passerelle `.1`, DHCP `.100-.150`. Un client de laboratoire rejoint le WLAN.

## Étapes

1. Placer WLC, AP, commutateur, routeur/DHCP et client. Configurer le réseau de gestion et l’adressage prévu.
2. Créer le VLAN 30 et vérifier le trunk entre le réseau d’accès, le routeur et le contrôleur si le modèle transporte les VLAN client de cette façon.
3. Dans l’interface de gestion du WLC, créer un WLAN nommé `FORMATION`, l’activer et lui attribuer le SSID homonyme.
4. Lier le WLAN au VLAN 30/interface client. Configurer la sécurité WPA2-AES ou WPA3 selon les capacités du matériel de test.
5. Confirmer que `AP-LAB` est enregistré sur le contrôleur. Vérifier l’adresse, le profil WLAN et le statut activé avant de connecter le client.
6. Associer le client au SSID; relever l’adresse reçue et la passerelle. Ne pas inclure la clé dans le rapport.

## Vérification et résultats attendus

Le WLC affiche le WLAN actif et l’AP en état enregistré/joint. Le client voit `FORMATION`, obtient `192.168.30.100-150`/24 et peut joindre `192.168.30.1`. En cas d’échec, examiner dans l’ordre : VLAN/uplink, adressage de gestion, état AP, WLAN activé, sécurité, DHCP.

## Livrable

Fournir le schéma, les paramètres non secrets du WLAN, les états AP/WLAN et les résultats DHCP/ping.

## Atelier pratique GNS3 — Valider les prérequis IP d’un WLAN contrôlé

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

**Manipulation :** GNS3 ne fournit pas par défaut de contrôleur WLAN/AP CAPWAP. Utiliser R1, SW1 et VPCS: R1 porte réseau gestion `192.0.2.0/24`, PC1 `.10` représente AP, PC2 `.20` représente WLC; vérifier route/ACL/MTU du chemin. Réaliser découverte/association dans Packet Tracer compatible ou matériel autorisé.

**Vérification et résultat attendu :**

```text
PC1> ping 192.0.2.20
R1# show ip route
R1# show access-lists
```

Le ping confirme seulement l’accessibilité L3; il ne prouve ni join CAPWAP, ni provisionnement de SSID.

**Dépannage et remise à zéro :** En cas d’échec, examiner VLAN, adresse, route et filtrage dans cet ordre; supprimer uniquement les ACL/routes ajoutées.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
