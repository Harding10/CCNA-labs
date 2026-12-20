**Niveau de difficulté : Intermédiaire**

# TP — Planifier les canaux Wi-Fi

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Préparer une réutilisation de canaux pour trois cellules voisines sans prétendre mesurer le spectre dans GNS3.

## Objectifs

- Repérer les recouvrements entre canaux.
- Construire un plan de canaux pour plusieurs cellules proches.
- Distinguer largeur de canal et numéro de canal.

## Prérequis

Connaître les bandes 2,4/5 GHz et le rôle d’un AP. Utiliser Packet Tracer/GNS3, un plan sur papier ou un simulateur RF hors ligne. Ne pas modifier le canal d’un réseau réel qui ne vous appartient pas.

## Topologie et configuration

Trois AP de laboratoire couvrent des salles voisines A, B et C, avec des clients de test. Pour le profil 2,4 GHz, utiliser des canaux de 20 MHz et le plan non chevauchant 1, 6, 11 (à adapter au domaine réglementaire et aux options autorisées). Un deuxième profil 5 GHz est fourni avec les canaux 36, 44 et 149, uniquement si ces canaux sont permis dans le pays et pris en charge par le matériel.

## Étapes

1. Dessiner les trois cellules qui se chevauchent partiellement et associer un AP à chaque salle.
2. Attribuer respectivement 1, 6 et 11 en 2,4 GHz. Inscrire le canal, la largeur et la puissance configurée dans une table.
3. Dans le simulateur, relever pour chaque client l’AP associé et la qualité de liaison. Si l’outil ne modélise pas les canaux, faire l’exercice sur le plan fourni et marquer le résultat comme théorique.
4. Construire un plan séparé en 5 GHz avec les canaux de l’énoncé. Vérifier la réglementation locale et l’éventuel mécanisme DFS avant d’utiliser un canal en équipement réel autorisé.
5. Comparer un plan où deux AP voisins partagent le même canal avec le plan réparti; expliquer que le partage de canal peut créer de la contention, tandis qu’un canal différent n’élimine pas tout problème radio.
6. Documenter les hypothèses : puissance identique, largeur 20 MHz, pas de mesure sur des réseaux extérieurs.

## Vérification et résultats attendus

Le plan 2,4 GHz utilise 1/6/11 sans recouvrement entre canaux adjacents dans le modèle courant. Les clients restent associés à l’AP attendu. La justification mentionne l’occupation de canal et la densité plutôt qu’une promesse de débit fixe.

## Livrable

Remettre le plan des cellules, le tableau AP/bande/canal/largeur et une courte justification des compromis.

## Atelier pratique GNS3 — Planifier un canal à partir d’un relevé radio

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

Créer les VLAN représentant les zones du plan, puis consigner un choix de canaux à partir du relevé fourni. Les commandes n’émettent ni ne mesurent de RF.

```text
SW1(config)# vlan 20
SW1(config-vlan)# name ZONE-1
SW1(config)# vlan 30
SW1(config-vlan)# name ZONE-2
SW1(config)# interface gi0/0
SW1(config-if)# switchport access vlan 20
SW1(config)# interface gi0/1
SW1(config-if)# switchport access vlan 30
SW1# show vlan brief
```
Associer les lignes de canal/largeur/réutilisation du cours aux zones 10/20/30 et justifier le plan à partir des mesures.

**Vérification et résultat attendu :**

```text
SW1# show vlan brief
SW1# show interfaces status
R1# show ip interface brief
```

Les VLAN/zones et le plan documenté concordent; choix des canaux reste une décision basée sur largeur de canal, réglementation et mesures externes, non une sortie IOSv.

**Dépannage et remise à zéro :** Si un port est dans le mauvais VLAN, le corriger sur le seul port de maquette; le reset du lab supprime les VLAN de test.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
