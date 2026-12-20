**Niveau de difficulté : Avancé**

# Observer OSPF sur un réseau broadcast

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Analyser le fonctionnement multi-accès; observer les voisinages et l’élection DR/BDR; différencier voisinage et adjacence FULL.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1, R2 et R3 connectés au même segment Ethernet isolé `10.0.123.0/24` (adresses .1, .2, .3); loopbacks `192.168.1.1/24`, `192.168.2.1/24`, `192.168.3.1/24`. Tous en aire 0, type broadcast par défaut.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Reliez les trois routeurs au même switch de laboratoire; adressez les interfaces et loopbacks. Activez OSPF 10 sur le LAN commun et les loopbacks, avec Router IDs uniques.
2. Sur chaque routeur, exécutez `show ip ospf interface g0/0`, `show ip ospf neighbor` et `show ip ospf database`. Notez qui est DR, BDR et DROTHER, et les états de voisinage.
3. Retirez temporairement le lien d’un routeur DROTHER et observez la transition; restaurez-le. N’utilisez pas `shutdown` sur un équipement partagé.
4. Comparez le nombre de voisinages possibles à l’adjacence Full: sur un broadcast, tous découvrent les voisins, mais les DROTHER ne forment pas chacun une adjacence FULL entre eux; échanges complets passent par DR/BDR.

## Vérification et résultats attendus

Le segment est identifié comme BROADCAST; un DR et un BDR sont élus. Les élections dépendent de la priorité puis du Router ID, pas d’une priorité de switch. Les résultats exacts varient selon le démarrage/élection initiale.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Un schéma DR/BDR/DROTHER, les sorties de voisinage/interfaces et une explication des échanges sur réseau multi-accès.

## Atelier pratique GNS3 — Observer OSPF sur un réseau broadcast


**Scénario :** Trois routeurs du même réseau Ethernet forment une adjacence OSPF broadcast; identifiez les voisins et, pour l’élection, le DR/BDR.

### Topologie et mise en place

1. Connectez R1, R2 et R3 à un même switch IOSvL2 (même VLAN), sur `Gi0/0`; attribuez respectivement `10.0.123.1/24`, `.2/24`, `.3/24`.
2. Définissez des Router IDs uniques et activez OSPF aire 0 sur le réseau partagé.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 10.0.123.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# router ospf 1
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 10.0.123.0 0.0.0.255 area 0
R1(config)# end
R2(config)# interface gi0/0
R2(config-if)# ip address 10.0.123.2 255.255.255.0
R2(config-if)# no shutdown
R2(config)# router ospf 1
R2(config-router)# router-id 2.2.2.2
R2(config-router)# network 10.0.123.0 0.0.0.255 area 0
R3(config)# interface gi0/0
R3(config-if)# ip address 10.0.123.3 255.255.255.0
R3(config-if)# no shutdown
R3(config)# router ospf 1
R3(config-router)# router-id 3.3.3.3
R3(config-router)# network 10.0.123.0 0.0.0.255 area 0
```

`show ip ospf neighbor` doit montrer les autres routeurs en FULL; `show ip ospf interface gi0/0` identifie le type broadcast et les rôles. Pour DR/BDR déterministes, configurez priorités avant `clear ip ospf process` (confirmez le prompt) dans cette maquette.

### Dépannage et remise à zéro

Vérifiez même subnet/VLAN, aire et Router IDs; `show ip ospf interface brief`/`show ip protocols` aident à isoler l’écart. Supprimez `router ospf 1` sur chaque routeur et restaurez les adresses si nécessaire.
