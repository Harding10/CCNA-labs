**Niveau de difficulté : Intermédiaire**

# Configurer une route statique d’hôte /32

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Utiliser un masque /32 pour un seul hôte; comparer la route d’hôte à celle du réseau; vérifier la priorité par préfixe le plus long.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1—R2 via `10.0.12.0/30`; R2 Loopback0 `192.168.20.1/24`; cible de test Loopback1 `192.168.20.99/32` sur R2. R1 .1, R2 .2 sur le transit.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez le transit et les loopbacks:
```ios
R2(config)# interface loopback0
R2(config-if)# ip address 192.168.20.1 255.255.255.0
R2(config)# interface loopback1
R2(config-if)# ip address 192.168.20.99 255.255.255.255
```
2. Sur R1, ajoutez d’abord la route réseau puis la route d’hôte:
```ios
R1(config)# ip route 192.168.20.0 255.255.255.0 10.0.12.2
R1(config)# ip route 192.168.20.99 255.255.255.255 10.0.12.2
R1# show ip route 192.168.20.99
R1# show ip route 192.168.20.50
```
3. Faites un ping des deux destinations et observez la route sélectionnée avec `show ip cef` si disponible.
4. Retirez seulement la route /32 (`no ip route 192.168.20.99 255.255.255.255 10.0.12.2`) et vérifiez que la route /24 continue d’acheminer le trafic vers .99.

## Vérification et résultats attendus

Une destination /32 choisit la route d’hôte, plus spécifique que /24; .50 utilise seulement la route réseau. Après retrait, .99 est encore joignable via le /24.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Une sortie de route pour .99 et .50, les pings et une explication de l’utilité d’une route d’hôte.

## Atelier pratique GNS3 — Configurer une route statique d’hôte /32


**Scénario :** Seul le serveur `198.51.100.10` doit être routé via R2 par une entrée `/32`.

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
R1(config)# ip route 198.51.100.10 255.255.255.255 10.0.12.2
R2(config)# ip route 192.0.2.10 255.255.255.255 10.0.12.1
```

`show ip route 198.51.100.10` doit afficher une route `/32` statique; ping entre les deux VPCS réussit seulement pour les hôtes explicitement routés.

### Dépannage et remise à zéro

Dépannage : confirmez `show ip interface brief`, next-hop directement joignable, masque et route retour. Inspectez `show ip route`/`show ip route <préfixe>`; retirez les statiques `no ip route ...` avant de restaurer le projet.
