**Niveau de difficulté : Intermédiaire**

# Identifier la route par défaut dans la table

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Reconnaître le préfixe `0.0.0.0/0`; interpréter la passerelle de dernier recours; vérifier son usage uniquement en absence de route plus spécifique.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

PC-A — R1 — R2 — R3 — PC-B. LAN-A 192.168.10.0/24; liens 10.0.12.0/30 et 10.0.23.0/30; LAN-B 192.168.30.0/24; réseau de test derrière R3 `198.51.100.0/24` (adresse de documentation, isolée).

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez les interfaces et placez une Loopback0 `198.51.100.1/24` sur R3. Ajoutez sur R3 la route de retour `192.168.10.0/24` via 10.0.23.1.
2. Sur R2, configurez une route par défaut vers R3 et une route de retour vers LAN-A:
```ios
R2(config)# ip route 0.0.0.0 0.0.0.0 10.0.23.2
R2(config)# ip route 192.168.10.0 255.255.255.0 10.0.12.1
R2# show ip route
R2# show ip route 198.51.100.1
```
3. Sur R1, configurez des routes vers 192.168.30.0/24 et 198.51.100.0/24 via 10.0.12.2, puis testez depuis R1/PC-A.
4. Comparez la recherche de `192.168.30.10` (route spécifique) à `198.51.100.1` (route par défaut sur R2). Retirez temporairement la route par défaut sur R2 et constatez l’absence de route pour la destination externe, puis restaurez-la.

## Vérification et résultats attendus

Une route connectée ou spécifique est retenue avant 0/0. `S* 0.0.0.0/0` et « Gateway of last resort » signalent la route statique par défaut. Le ping doit réussir avec les routes retour correspondantes.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Les sorties de table avant/après retrait, un tableau des destinations et de la route retenue, plus la démonstration du ping.

## Atelier pratique GNS3 — Identifier la route par défaut dans la table


**Scénario :** R1 envoie toute destination sans route plus spécifique vers R2 grâce à une route de dernier recours.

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
R1(config)# ip route 0.0.0.0 0.0.0.0 10.0.12.2
R2(config)# ip route 192.0.2.0 255.255.255.0 10.0.12.1
```

`show ip route` sur R1 doit marquer `S* 0.0.0.0/0`; retour sur R2 est nécessaire. PC-A `ping 198.51.100.10` atteint PC-B.

### Dépannage et remise à zéro

Dépannage : confirmez `show ip interface brief`, next-hop directement joignable, masque et route retour. Inspectez `show ip route`/`show ip route <préfixe>`; retirez les statiques `no ip route ...` avant de restaurer le projet.
