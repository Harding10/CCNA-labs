**Niveau de difficulté : Intermédiaire**

# Énoncé — Segmenter deux VLAN et dépanner un trunk

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Objectifs pédagogiques

Segmenter deux groupes d’hôtes en VLAN distincts, assurer leur routage et
diagnostiquer un VLAN retiré par erreur du trunk inter-switch.

## Prérequis et sécurité

Connaître Ethernet, IPv4 et la navigation IOS utiles au thème. Travailler exclusivement dans Packet Tracer, GNS3 ou une maquette isolée; ne pas relier l’exercice à Internet ou à un réseau de production. Les noms d’interfaces et certaines commandes varient selon le modèle; vérifier leur disponibilité avant usage.

## Topologie et adressage

Utilisez quatre hôtes, deux switches L2 et un routeur-on-a-stick :
`PC-A/PC-C — S1 — S2 — PC-B/PC-D`, avec R1 relié à S1 par un trunk.
PC-A et PC-B appartiennent au VLAN 10 BUREAU (`192.0.2.0/24`, passerelle
`192.0.2.1`); PC-C et PC-D appartiennent au VLAN 20 SUPPORT
(`198.51.100.0/24`, passerelle `198.51.100.1`). Chaque switch a un hôte de
chaque VLAN. Les trunks S1–S2 et S1–R1 autorisent uniquement les VLAN 10 et 20.

## Configuration de départ

Créez les deux VLAN sur S1 et S2, configurez les ports d’hôtes en access et
les deux liens trunk. Sur R1, configurez les sous-interfaces 802.1Q et les
passerelles indiquées. Le réseau doit être fonctionnel avant l’injection de la
panne.

## Manipulations

1. Dessinez le câblage, le plan IP et la correspondance ports/VLAN.
2. Vérifiez que les quatre hôtes communiquent avec leur passerelle et que PC-A
   peut joindre PC-B ainsi que PC-C et PC-D.
3. Retirez temporairement le VLAN 20 de la liste des VLAN autorisés sur le
   trunk S1–S2. Relevez les pings avant et après la panne, sans changer autre
   chose.
4. Utilisez `show vlan brief`, `show interfaces trunk`,
   `show ip interface brief` et `show ip route` pour localiser le défaut.
5. Rétablissez le VLAN 20 sur le trunk, répétez les pings et sauvegardez ou
   restaurez l’état initial du projet.

## Vérification et résultats attendus

Les hôtes locaux à chaque switch gardent leur accès à leur passerelle. Pendant
la panne, les communications du VLAN 20 à travers S1–S2 échouent, tandis que le
VLAN 10 reste fonctionnel. Après correction, les deux VLAN communiquent entre
switches et leurs passerelles.

## Livrable

Fichier Packet Tracer/GNS3, schéma, tableau d’adressage/ports, configurations, commandes, tests et retour d’expérience.

## Atelier pratique GNS3 — Reproduire le même scénario

**Scénario :** Deux VLAN traversent le trunk S1–S2 et sont routés par R1; la
panne contrôlée retire le VLAN 20 de ce trunk.

### Topologie et mise en place

1. Reliez S1 et S2 sur `Gi0/0`; reliez R1 `Gi0/0` au port `Gi0/1` de S1.
   Sur chacun des switches, placez PC-A/PC-C ou PC-B/PC-D sur `Gi0/2` et
   `Gi0/3`.
2. Configurez les VPCS : PC-A `192.0.2.10/24 192.0.2.1`, PC-B
   `192.0.2.20/24 192.0.2.1`, PC-C `198.51.100.10/24 198.51.100.1`,
   PC-D `198.51.100.20/24 198.51.100.1`.

### Configuration IOS / VPCS

```ios
S1(config)# vlan 10
S1(config-vlan)# name BUREAU
S1(config)# vlan 20
S1(config-vlan)# name SUPPORT
S1(config)# interface gi0/0
S1(config-if)# switchport mode trunk
S1(config-if)# switchport trunk allowed vlan 10,20
S1(config)# interface gi0/1
S1(config-if)# switchport mode trunk
S1(config-if)# switchport trunk allowed vlan 10,20
S1(config)# interface gi0/2
S1(config-if)# switchport mode access
S1(config-if)# switchport access vlan 10
S1(config)# interface gi0/3
S1(config-if)# switchport mode access
S1(config-if)# switchport access vlan 20
S2(config)# vlan 10
S2(config-vlan)# name BUREAU
S2(config)# vlan 20
S2(config-vlan)# name SUPPORT
S2(config)# interface gi0/0
S2(config-if)# switchport mode trunk
S2(config-if)# switchport trunk allowed vlan 10,20
S2(config)# interface gi0/2
S2(config-if)# switchport mode access
S2(config-if)# switchport access vlan 10
S2(config)# interface gi0/3
S2(config-if)# switchport mode access
S2(config-if)# switchport access vlan 20
R1(config)# interface g0/0
R1(config-if)# no shutdown
R1(config)# interface g0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 192.0.2.1 255.255.255.0
R1(config)# interface g0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 198.51.100.1 255.255.255.0
```

`show interfaces trunk` doit indiquer les VLAN 10 et 20. Depuis chaque VPCS,
testez sa passerelle et les hôtes distants. Retirez ensuite VLAN 20 de la liste
autorisée sur le trunk S1–S2 (`Gi0/0`) des deux côtés. Les pings VLAN 20
traversant le trunk échouent; ceux du VLAN 10 continuent. Rétablissez
`switchport trunk allowed vlan 10,20` sur les deux extrémités et retestez.

### Dépannage et remise à zéro

Vérifiez VLAN, ports access, trunk S1–S2 et trunk S1–R1. Restaurez
`switchport trunk allowed vlan 10,20` sur les deux ports inter-switch.
