**Niveau de difficulté : Intermédiaire**

# TP — Lire une liaison radio et son atténuation

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Comparer deux emplacements à partir d’un RSSI fourni et distinguer perte RF d’une panne de chemin Ethernet.

## Objectifs

- Interpréter le RSSI en dBm et la qualité relative d’une liaison.
- Relier distance/obstacles à l’atténuation sans prétendre à une loi exacte.
- Distinguer puissance reçue, débit négocié et débit applicatif.

## Prérequis

Notions de signal radio, AP, client et unités dBm. Packet Tracer/GNS3 convient pour dessiner la topologie; une feuille de calcul suffit pour exploiter les mesures fictives. Une observation RF réelle n’est permise que dans un laboratoire isolé autorisé.

## Topologie et mesures

Un AP `LAB-RF` dessert un client aux positions P1, P2 et P3. Maintenir les mêmes équipements et paramètres. Relevés fournis (exercice hors émission) :

| Position | Distance/obstacle | RSSI | Débit applicatif |
|---|---|---:|---:|
| P1 | 2 m, vue directe | -42 dBm | 180 Mb/s |
| P2 | 8 m, une cloison | -61 dBm | 84 Mb/s |
| P3 | 15 m, deux cloisons | -75 dBm | 18 Mb/s |

## Étapes

1. Dessiner l’AP et les trois positions; noter que la puissance d’émission et l’orientation restent constantes.
2. Reporter RSSI et débit dans un tableau. Classer chaque position du signal le plus fort au plus faible.
3. Calculer les écarts de RSSI entre P1/P2 et P2/P3 (soustraction des valeurs en dBm); ne pas convertir ces écarts en distance linéaire.
4. Tracer RSSI et débit sur deux axes ou dans deux tableaux. Relever que la baisse du débit n’est pas nécessairement proportionnelle à celle du RSSI.
5. Formuler une hypothèse expliquant les écarts (distance, murs, réflexion, bruit de fond), puis indiquer quelles mesures supplémentaires seraient nécessaires pour la vérifier.

## Vérification et résultats attendus

P1 présente le signal le plus fort (-42 dBm) et le débit le plus élevé dans ce jeu de données. Le RSSI plus négatif correspond ici à un signal reçu plus faible. Les mesures ne permettent pas d’isoler l’effet de chaque obstacle et ne constituent pas une règle universelle.

## Livrable

Remettre le schéma, les calculs d’écart, un graphique ou tableau comparatif et une conclusion précisant les limites des données.

## Atelier pratique GNS3 — Évaluer une liaison avec mesures documentées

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

Séparer les deux zones de mesure en VLAN filaires et noter le relevé RSSI fourni dans la fiche; aucune commande IOS ne produit de RSSI.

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
Compléter le tableau séparément avec distance, obstacles, bande et RSSI mesuré dans l’exercice radio fourni/autorisé.

**Vérification et résultat attendu :**

```text
PC1> ping 192.0.2.1
PC2> ping 198.51.100.1
R1# show interfaces g0/0
```

Les pings prouvent uniquement le chemin filaire; la comparaison radio doit provenir des valeurs fournies/outil RF et mentionner l’incertitude de mesure.

**Dépannage et remise à zéro :** Si la connectivité filaire échoue, traiter VLAN/IP avant d’interpréter le relevé RF; ne pas inventer de RSSI ou de portée à partir de GNS3.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
