**Niveau de difficulté : Intermédiaire**

# TP — Diagnostiquer un client Linux

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Un poste client n’atteint pas le service; isoler couche IP/VLAN dans le simulateur sans ajouter une procédure Linux alternative.

## Objectifs

- Examiner la connexion Wi-Fi, l’adressage et la route par défaut.
- Utiliser `nmcli`, `ip` et `ping` pour vérifier une liaison client.
- Corriger une panne DHCP simulée.

## Prérequis

Linux avec NetworkManager (ou commandes équivalentes), ou simulateur réseau pour reproduire le scénario. Tout équipement réel doit appartenir au laboratoire isolé autorisé.

## Topologie et configuration

`LNX1` — AP `LAB-LINUX` — routeur/DHCP `R1`. Réseau `192.168.70.0/24`, passerelle `.1`, pool `.100-.150`. Le scénario de panne réversible est un bail manquant ou un mauvais SSID dans la maquette.

## Étapes

1. Lister les interfaces et connexions avec `ip link` et `nmcli device status`. Repérer l’interface Wi-Fi (souvent `wlan0` ou `wlp…`).
2. Consulter `nmcli connection show --active` et vérifier que le profil autorisé `LAB-LINUX` est actif. Ne pas tenter de se connecter à un autre réseau.
3. Se connecter au profil de labo depuis l’interface graphique ou, si le profil est déjà fourni, `nmcli connection up id LAB-LINUX`. Ne pas placer le secret de labo en clair dans l’historique shell.
4. Exécuter `ip -4 addr show` et `ip route`; relever l’adresse et la route par défaut. Exécuter `ping -c 4 127.0.0.1`, puis `ping -c 4 192.168.70.1`.
5. En cas d’adresse absente, contrôler l’état d’association, le VLAN client et le pool DHCP dans la maquette; renouveler la connexion avec l’outil NetworkManager après correction.
6. Restaurer la configuration nominale et refaire les commandes. Éviter les captures comprenant des clés, adresses publiques ou profils personnels.

## Vérification et résultats attendus

L’interface est connectée au profil `LAB-LINUX`, possède une adresse `.100-.150/24`, une route par défaut via `.1` et atteint la passerelle. Si le ping de boucle locale réussit mais celui de la passerelle échoue, poursuivre sur association, adressage, VLAN et route.

## Livrable

Remettre les commandes et sorties expurgées, un tableau « couche / observation / conclusion » et la correction apportée.

## Atelier pratique GNS3 — Émuler le chemin IP d’un client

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

**Manipulation :** GNS3 VPCS représente uniquement la connectivité IP câblée, pas Linux ni une carte Wi-Fi. Reprendre les observations OS déjà décrites dans la leçon; pour le lab GNS3, connecter PC1 au VLAN client et saisir l’adresse selon le plan, sans ajouter d’outils système supplémentaires.

**Vérification et résultat attendu :**

```text
PC1> show ip
PC1> ping 192.0.2.1
R1# show ip interface brief
```

Le test VPCS vérifie la passerelle et l’adressage de la maquette; il ne constitue pas un test de pilote, association ou commande Linux.

**Dépannage et remise à zéro :** En cas d’échec, contrôler uniquement l’IP VPCS, VLAN et port IOS; revenir à l’adresse du plan.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
