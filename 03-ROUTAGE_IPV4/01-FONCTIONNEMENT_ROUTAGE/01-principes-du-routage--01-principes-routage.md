**Niveau de difficulté : Intermédiaire**

# Comprendre le rôle du routage IPv4

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Distinguer réseau local et réseau distant; expliquer la décision de transfert; vérifier le retour du trafic.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

PC-A — R1 — R2 — PC-B. LAN-A 192.168.10.0/24 (R1 G0/0 .1, PC-A .10); lien R1–R2 10.0.12.0/30 (R1 G0/1 .1, R2 G0/1 .2); LAN-B 192.168.20.0/24 (R2 G0/0 .1, PC-B .10). Passerelles des PC: .1 de leur LAN.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Dans Packet Tracer ou une maquette isolée, reliez chaque PC à son routeur et les routeurs entre eux. Adaptez les noms d’interfaces au matériel; n’utilisez pas de réseau de production.
2. Configurez les interfaces et vérifiez les réseaux directement connectés:
```ios
R1(config)# interface g0/0
R1(config-if)# ip address 192.168.10.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# interface g0/1
R1(config-if)# ip address 10.0.12.1 255.255.255.252
R1(config-if)# no shutdown
R2(config)# interface g0/1
R2(config-if)# ip address 10.0.12.2 255.255.255.252
R2(config-if)# no shutdown
R2(config)# interface g0/0
R2(config-if)# ip address 192.168.20.1 255.255.255.0
R2(config-if)# no shutdown
```
3. Ajoutez les routes distantes, puis observez la décision du routeur:
```ios
R1(config)# ip route 192.168.20.0 255.255.255.0 10.0.12.2
R2(config)# ip route 192.168.10.0 255.255.255.0 10.0.12.1
R1# show ip route
R1# show ip route 192.168.20.10
```
4. Depuis PC-A, lancez `ping 192.168.20.10`, puis `tracert 192.168.20.10` (ou `traceroute` depuis IOS). Expliquez pourquoi R1 transmet au routeur R2 au lieu de résoudre l’adresse MAC du PC-B sur son LAN.

## Vérification et résultats attendus

Les deux routeurs doivent afficher leurs réseaux locaux en C et le lien en C; la route distante apparaît en S. Le ping réussit dans les deux sens et le traceroute traverse R1 puis R2.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Un schéma annoté, les tables `show ip route` de R1/R2 et une courte explication de la route choisie et du prochain saut.

## Atelier pratique GNS3 — Comprendre le rôle du routage IPv4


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
