**Niveau de difficulté : Avancé**

# TP — Suivre les plans de contrôle et de données

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Distinguer réseau de gestion et chemin utilisateur en observant des interfaces et routes séparées.

## Objectifs

- Identifier les rôles AP, contrôleur, commutateur, DHCP et client.
- Suivre séparément la gestion de l’AP et le trafic utilisateur.
- Diagnostiquer une panne simulée en localisant le plan concerné.

## Prérequis

Connaître les VLAN et l’adressage IPv4. Packet Tracer/GNS3 ou diagramme de laboratoire hors ligne; les protocoles exacts dépendent de la plateforme. Ne pas scanner ou tenter de joindre un contrôleur réel.

## Topologie et configuration

Maquette : client `192.168.40.50` — AP léger `AP1` — `SW1` — `WLC1` réseau de gestion `192.168.10.10`; passerelle et DHCP côté `R1`. WLAN `LAB-CENTRAL`, VLAN client 40 (`192.168.40.0/24`). Représenter le canal de gestion AP-contrôleur et le chemin de données vers la passerelle; le tunnel ou mode de commutation dépend de l’implémentation.

## Étapes

1. Dessiner deux chemins distincts : AP↔WLC pour gestion/contrôle, puis client↔AP↔réseau filaire pour les données.
2. Configurer dans le simulateur l’AP enregistré, un WLAN actif et le VLAN client 40. Vérifier l’adressage de gestion et l’uplink.
3. Valider le plan de contrôle : statut AP joint, WLAN diffusé/activé, paramètres reçus du WLC.
4. Valider le plan de données : connecter le client, obtenir un bail DHCP, puis pinguer sa passerelle `192.168.40.1`.
5. Dans une copie de la maquette, simuler uniquement une panne contrôlée en désactivant le WLAN; observer que l’AP reste géré alors que le client ne peut plus rejoindre le SSID. Restaurer ensuite la configuration.
6. Dans une seconde copie, interrompre le lien de gestion AP-WLC; relever que l’état AP change et noter le comportement client prévu par la plateforme (qui peut varier).
7. Restaurer tous les liens et sauvegarder le projet.

## Vérification et résultats attendus

Le dessin distingue contrôle et données. La désactivation du WLAN affecte l’accès client sans nécessairement déconnecter l’AP du contrôleur; l’interruption de gestion se voit dans l’état d’enregistrement. Ne pas généraliser le comportement de survie sans documentation constructeur.

## Livrable

Remettre le schéma annoté, un tableau « panne / plan affecté / symptôme / vérification / restauration » et une capture de l’état nominal.

## Atelier pratique GNS3 — Tracer contrôle et données dans une maquette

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

Remplacer le LAN commun par deux VLAN de représentation; cette configuration valide segmentation et routage uniquement, sans CAPWAP.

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
Annoter explicitement quelles liaisons seraient plan de contrôle et données dans l’architecture étudiée.

**Vérification et résultat attendu :**

```text
SW1# show interfaces trunk
R1# show ip route connected
PC1> ping 192.0.2.1
PC2> ping 198.51.100.1
```

Deux sous-réseaux directement connectés sont visibles; la séparation des flux est vérifiable au niveau IP, pas comme tunnel WLAN/CAPWAP.

**Dépannage et remise à zéro :** Si un client est dans le mauvais réseau, vérifier port access et dot1Q; reset les sous-interfaces et VLAN temporaires.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
