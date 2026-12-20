**Niveau de difficulté : Avancé**

# OSPF sur un lien point-à-point

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Configurer le type réseau OSPF point-à-point; observer l’absence d’élection DR/BDR; confirmer les routes reçues.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1—R2 via lien dédié `10.0.12.0/30`; loopbacks de test R1 `192.168.1.1/24`, R2 `192.168.2.1/24`. Sur lien Ethernet, définissez explicitement le type OSPF p2p des deux côtés; pour un vrai port série p2p, adaptez les interfaces.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Adressez le lien et les loopbacks, puis activez le processus OSPF 10 en aire 0. Sur les deux interfaces de transit Ethernet, forcez le type réseau:
```ios
R1(config)# interface g0/0
R1(config-if)# ip ospf network point-to-point
R1(config)# router ospf 10
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 10.0.12.0 0.0.0.3 area 0
R1(config-router)# network 192.168.1.0 0.0.0.255 area 0
```
Répliquez sur R2 avec ID 2.2.2.2 et ses préfixes.
2. Vérifiez `show ip ospf interface g0/0`, `show ip ospf neighbor` et `show ip route ospf`.
3. Comparez l’état réseau avant/après avec le type broadcast si la maquette Ethernet le permet; n’effectuez ce changement que sur les deux extrémités, puis restaurez p2p.

## Vérification et résultats attendus

L’adjacence est FULL sans élection DR/BDR sur un réseau OSPF point-à-point. R1 apprend la loopback de R2 en O; les paramètres réseau doivent être cohérents des deux côtés.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Les sorties interface OSPF et voisinage, route apprise, et un bref contraste entre p2p et broadcast.

## Atelier pratique GNS3 — OSPF sur un lien point-à-point


**Scénario :** Un lien Ethernet direct est forcé en type OSPF point-à-point afin d’observer une adjacency FULL sans élection DR/BDR.

### Topologie et mise en place

1. Reliez directement R1 `Gi0/0` et R2 `Gi0/0`; adressez `10.0.12.1/30` et `.2/30`.
2. Définissez les loopbacks de test `192.0.2.1/32` et `198.51.100.1/32`, et appliquez le type point-à-point aux deux extrémités.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 10.0.12.1 255.255.255.252
R1(config-if)# ip ospf network point-to-point
R1(config-if)# no shutdown
R1(config)# interface loopback0
R1(config-if)# ip address 192.0.2.1 255.255.255.255
R1(config)# router ospf 10
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 10.0.12.0 0.0.0.3 area 0
R1(config-router)# network 192.0.2.1 0.0.0.0 area 0
R2(config)# interface gi0/0
R2(config-if)# ip address 10.0.12.2 255.255.255.252
R2(config-if)# ip ospf network point-to-point
R2(config-if)# no shutdown
R2(config)# interface loopback0
R2(config-if)# ip address 198.51.100.1 255.255.255.255
R2(config)# router ospf 10
R2(config-router)# router-id 2.2.2.2
R2(config-router)# network 10.0.12.0 0.0.0.3 area 0
R2(config-router)# network 198.51.100.1 0.0.0.0 area 0
```

`show ip ospf interface gi0/0` annonce point-to-point; `show ip ospf neighbor` FULL, sans rôles DR/BDR; R1 apprend `198.51.100.1/32`.

### Dépannage et remise à zéro

Si voisinage down, vérifiez que le type et l’aire correspondent des deux côtés, IP/mask et interface up. Remettez le réseau broadcast avec `no ip ospf network point-to-point` si vous comparez; supprimez OSPF après le lab.
