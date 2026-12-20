**Niveau de difficulté : Intermédiaire**

# Suivre le cheminement d’un paquet IPv4

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Observer encapsulation/désencapsulation à chaque saut; distinguer TTL, IP et adresses MAC; utiliser traceroute pour localiser un saut.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

PC-A — R1 — R2 — R3 — PC-B. LAN-A 192.168.10.0/24; R1–R2 10.0.12.0/30; R2–R3 10.0.23.0/30; LAN-B 192.168.30.0/24. PC-A .10, PC-B .10, routeurs .1/.2 sur les liens et .1 sur les LAN.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez les adresses d’interface selon le plan, ainsi que les passerelles PC-A `192.168.10.1` et PC-B `192.168.30.1`. Ajoutez les routes statiques aller/retour sur chaque routeur vers les réseaux non directement connectés.
2. Vérifiez le chemin IP sur les routeurs avec `show ip route` et la connectivité avec `ping` depuis les deux PC.
3. Dans Packet Tracer Simulation, filtrez ICMP et lancez un ping PC-A → PC-B. À chaque routeur, consignez: interface entrante, décrément du TTL (d’un), interface sortante, MAC source/destination de la nouvelle trame. Ne modifiez pas les paquets d’un réseau réel.
4. Lancez `tracert 192.168.30.10` depuis PC-A (ou `traceroute 192.168.30.10` depuis R1). Comparez les sauts affichés à la topologie. Relancez `show ip arp` après le ping pour observer les résolutions voisines.

## Vérification et résultats attendus

Le TTL diminue à chaque routeur; une nouvelle trame de couche 2 est construite sur chaque lien, tandis que les IP restent inchangées en l’absence de NAT. Le traceroute révèle R1, R2 et R3, sous réserve du filtrage ICMP/UDP de la plateforme.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Un tableau chronologique du ping avec TTL, IP source/destination, MAC par lien et saut traceroute; joindre les sorties `show ip route`.

## Atelier pratique GNS3 — Suivre le cheminement d’un paquet IPv4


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
