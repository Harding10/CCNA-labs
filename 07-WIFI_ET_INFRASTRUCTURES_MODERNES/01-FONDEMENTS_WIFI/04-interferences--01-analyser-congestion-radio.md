**Niveau de difficulté : Intermédiaire**

# TP — Analyser une congestion radio simulée

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Un relevé fictif révèle des canaux qui se chevauchent; proposer une correction et valider uniquement la connectivité simulée.

## Objectifs

- Différencier contention sur canal partagé et recouvrement de canaux.
- Analyser des symptômes RF à partir d’un jeu de données fictif.
- Proposer des actions non perturbatrices et vérifiables.

## Prérequis

Connaître AP, canal, largeur de canal, RSSI et débit. Le laboratoire est entièrement hors ligne dans Packet Tracer/GNS3, un tableur ou un simulateur RF. **Ne créez aucune interférence, émission parasite, brouillage ou charge artificielle sur les ondes.**

## Topologie et données

Deux AP autorisés, `AP-A` et `AP-B`, couvrent des salles adjacentes; trois clients appartiennent au laboratoire. Données de diagnostic fournies :

| Scénario | Canal AP-A/AP-B | Utilisation fictive | Perte de paquets | Débit client |
|---|---|---:|---:|---:|
| S1 | 6 / 6 | 78 % | 1 % | 22 Mb/s |
| S2 | 6 / 8 | 71 % | 5 % | 9 Mb/s |
| S3 | 1 / 11 | 32 % | 0 % | 68 Mb/s |

## Étapes

1. Représenter les deux cellules et identifier les clients concernés.
2. Reporter les indicateurs des scénarios S1 à S3 sans générer de trafic RF.
3. Pour chaque ligne, qualifier l’indice dominant : partage de temps sur le même canal, recouvrement partiel, ou environnement plus favorable.
4. Proposer une configuration de test prudente : canaux planifiés, largeur raisonnable, puissance cohérente avec la couverture. Dans le simulateur, modifier le plan puis relever uniquement les effets simulés.
5. Si un équipement physique autorisé est utilisé, réserver le laboratoire, vérifier les fréquences permises, réduire au minimum la puissance et arrêter les essais à la fin. Ne jamais viser ni perturber un tiers.
6. Lister les contrôles complémentaires : charge des clients, câblage/uplink, erreurs, capacités de l’AP et configuration IP.

## Vérification et résultats attendus

S1 illustre une forte occupation avec partage de canal; S2 combine occupation élevée et pertes, sans permettre à elle seule d’en établir la cause; S3 est le scénario le plus performant parmi les données. Un diagnostic distingue corrélation et causalité.

## Livrable

Remettre le schéma annoté, le classement des scénarios et un plan de test sécurisé indiquant mesures avant/après et critères d’arrêt.

## Atelier pratique GNS3 — Analyser une congestion à partir d’un scénario radio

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

Utiliser les données de congestion du cours comme entrée; configurer deux zones L2 pour vérifier que la connectivité filaire reste distincte de l’analyse RF.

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
Consigner canaux et largeur retenus à partir du relevé; ne pas interpréter une perte de ping comme une interférence mesurée.

**Vérification et résultat attendu :**

```text
SW1# show vlan brief
R1# show ip interface brief
PC1> ping 192.0.2.1
PC2> ping 198.51.100.1
```

La simulation prouve le bon fonctionnement IP des zones, mais aucune valeur de canal/interférence n’est générée par IOSv. La recommandation cite le relevé et le plan de réutilisation.

**Dépannage et remise à zéro :** Une perte de ping ne démontre pas une interférence; vérifier câble/VLAN/IP. Garder les données RF d’origine et restaurer les ports du LAN de base.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
