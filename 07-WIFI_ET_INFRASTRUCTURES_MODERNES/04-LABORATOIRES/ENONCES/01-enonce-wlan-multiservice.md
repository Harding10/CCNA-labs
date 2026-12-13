**Niveau de difficulté : Intermédiaire**

# Énoncé — Déployer un WLAN de formation multi-VLAN

> **Scénario :** Déployer deux VLAN de service avec clients distincts, puis rendre compte de la frontière entre simulation et RF.

## Objectifs

- Concevoir un accès Wi-Fi de formation avec segmentation utilisateur/gestion.
- Configurer AP, commutateur, passerelle et DHCP dans une maquette.
- Valider association, adressage et connectivité sans exposer de secrets.

## Prérequis

VLAN, trunk 802.1Q, IPv4 `/24`, DHCP, WLAN et sécurité WPA2-AES/WPA3. Packet Tracer/GNS3 est recommandé; un AP physique ne peut être utilisé que dans un laboratoire isolé et autorisé. Aucun test sur un WLAN tiers.

## Topologie / plan

Construire `2 clients Wi-Fi — AP1 — SW1 — R1`, avec un serveur DHCP de laboratoire facultatif.

| Usage | VLAN | Réseau / passerelle | Adressage |
|---|---:|---|---|
| Gestion AP | 10 | `192.168.10.0/24`, `.1` | AP `.2` statique |
| Clients | 20 | `192.168.20.0/24`, `.1` | DHCP `.100-.150` |

SSID `FORMATION-LAB`, WPA2-AES ou WPA3. Employer une clé fictive robuste hors livrable.

## Étapes

1. Créer le schéma et étiqueter interfaces, VLAN, passerelles et liens trunk/access.
2. Configurer les VLAN 10 et 20 ainsi que les trunks nécessaires; limiter les VLAN autorisés à ceux du scénario.
3. Configurer les sous-interfaces/SVI de R1 pour `.10.1` et `.20.1`, puis les pools DHCP client avec exclusion `.1-.50`.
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

Pour ce scénario, remplacer le LAN commun par le mapping VLAN du tableau; les deux VPCS sont des clients câblés de test, pas des stations Wi-Fi.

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
R1(config-subif)# ip address 192.0.2.1 255.255.255.0
R1(config)# interface g0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 198.51.100.1 255.255.255.0
PC1> ip 198.51.100.10/24 198.51.100.1
PC2> ip 198.51.100.11/24 198.51.100.1
```
Pour tester SSID/WPA/association, transférer le scénario à Packet Tracer compatible ou à un AP physique isolé.

**Vérification et résultat attendu :**

```text
SW1# show vlan brief
SW1# show interfaces trunk
R1# show ip interface brief
PC1> ping 198.51.100.1
```

Les clients restent en VLAN20 et atteignent leur passerelle; la gestion est séparée. GNS3 ne fournit ni signal, association ni contrôleur WLAN.

**Dépannage et remise à zéro :** Vérifier trunk autorisé, port client, dot1Q et DHCP/adresse; supprimer seulement VLAN/interfaces créés et ne pas enregistrer de clé réelle.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
