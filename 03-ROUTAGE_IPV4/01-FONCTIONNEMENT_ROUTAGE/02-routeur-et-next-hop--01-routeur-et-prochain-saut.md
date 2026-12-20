**Niveau de difficulté : Intermédiaire**

# Routeur et prochain saut

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Repérer l’interface de sortie et le next-hop; différencier résolution ARP locale et acheminement entre routeurs; prédire le saut suivant.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

PC-A — R1 — R2 — R3 — PC-B. LAN-A 192.168.10.0/24; liaisons 10.0.12.0/30 et 10.0.23.0/30; LAN-B 192.168.30.0/24. R1/R2/R3 ont respectivement .1/.2, .1/.2 sur les deux liaisons; les interfaces LAN des routeurs valent .1 et les PC .10.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Attribuez les adresses aux interfaces (masque /30 sur les liaisons, /24 sur les LAN), activez-les avec `no shutdown`, puis vérifiez les liens avec `show ip interface brief`.
2. Configurez une route vers le LAN-B sur R1 et une route de retour sur R3; faites transiter R2 en ajoutant les routes nécessaires:
```ios
R1(config)# ip route 192.168.30.0 255.255.255.0 10.0.12.2
R2(config)# ip route 192.168.30.0 255.255.255.0 10.0.23.2
R2(config)# ip route 192.168.10.0 255.255.255.0 10.0.12.1
R3(config)# ip route 192.168.10.0 255.255.255.0 10.0.23.1
```
3. Sur R1, exécutez `show ip route 192.168.30.10`, puis `show ip cef 192.168.30.10` si la plateforme le prend en charge. Notez le next-hop (10.0.12.2) et l’interface d’envoi.
4. Capturez un ping PC-A vers PC-B en mode Simulation. Identifiez la trame Ethernet locale vers R1, puis la nouvelle trame émise par R1 vers R2. La MAC change à chaque lien; les adresses IP source/destination restent celles des hôtes (hors NAT).

## Vérification et résultats attendus

Le premier routeur choisit R2 comme prochain saut. ARP résout la MAC du prochain saut sur le segment local; il ne recherche pas la MAC du PC distant. Le ping aboutit si chaque routeur possède une route aller et retour.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Une capture annotée d’un paquet sur deux liens et un tableau « route choisie / next-hop / interface de sortie » pour R1 et R2.

## Atelier pratique GNS3 — Routeur et prochain saut


**Scénario :** Un paquet de PC-A vers PC-B traverse R1 puis R2; observez les décisions de transfert à chaque saut.

### Topologie et mise en place

1. Créez `PC-A — R1 — R2 — PC-B`; R1–R2=`10.0.12.0/30` (.1/.2), LANs=`192.0.2.0/24` et `198.51.100.0/24` (.1 passerelles). VPCS : `PC-A> ip 192.0.2.10/24 192.0.2.1`; `PC-B> ip 198.51.100.10/24 198.51.100.1`.
2. Adressez `Gi0/0` LAN et `Gi0/1` transit sur chaque routeur, `no shutdown`; vérifiez les interfaces avant d’ajouter la route.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# interface gi0/1
R1(config-if)# ip address 10.0.12.1 255.255.255.252
R1(config-if)# no shutdown
R2(config)# interface gi0/0
R2(config-if)# ip address 10.0.12.2 255.255.255.252
R2(config-if)# no shutdown
R2(config)# interface gi0/1
R2(config-if)# ip address 198.51.100.1 255.255.255.0
R2(config-if)# no shutdown
R1(config)# ip route 198.51.100.0 255.255.255.0 10.0.12.2
R2(config)# ip route 192.0.2.0 255.255.255.0 10.0.12.1
```

`show ip route` montre les préfixes distants en `S`; `traceroute 198.51.100.10` sur IOS/VPCS (selon support), puis ping de PC-A à PC-B, confirment le chemin aller-retour.

### Dépannage et remise à zéro

Dépannage : confirmez `show ip interface brief`, next-hop directement joignable, masque et route retour. Inspectez `show ip route`/`show ip route <préfixe>`; retirez les statiques `no ip route ...` avant de restaurer le projet.
