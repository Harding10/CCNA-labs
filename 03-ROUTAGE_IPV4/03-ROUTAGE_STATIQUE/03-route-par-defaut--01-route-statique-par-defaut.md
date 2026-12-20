**Niveau de difficulté : Intermédiaire**

# Configurer une route statique par défaut

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Installer une route de dernier recours; confirmer sa résolution de next-hop; prévoir les routes retour et analyser une destination sans route spécifique.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

PC-A — R1 — R2 — R3 — serveur de test (Loopback0 `198.51.100.10/24`). LAN-A `192.168.10.0/24`; transit R1–R2 `10.0.12.0/30`; R2–R3 `10.0.23.0/30`.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez les liens; créez sur R3 la loopback de test. R3 doit avoir une route vers 192.168.10.0/24 via 10.0.23.1; R2 une route retour vers LAN-A via 10.0.12.1.
2. Sur R1, ajoutez une seule route par défaut vers le routeur amont:
```ios
R1(config)# ip route 0.0.0.0 0.0.0.0 10.0.12.2
R1# show ip route 0.0.0.0
R1# show ip route 198.51.100.10
```
3. Testez le ping de R1 vers la loopback, puis depuis PC-A. Comparez avec une adresse de LAN directement connecté (qui suit la route connectée, pas la route par défaut).
4. Si le test échoue, suivez chaque saut avec `traceroute` et vérifiez le retour; une route par défaut sur R1 ne crée pas de route retour sur R2/R3.

## Vérification et résultats attendus

R1 installe `S* 0.0.0.0/0 via 10.0.12.2`; elle ne s’applique qu’en l’absence de meilleure correspondance. La destination est joignable seulement lorsque tous les routeurs intermédiaires connaissent aussi un chemin retour.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Une capture de table avant/après ajout de 0/0, résultats de tests et schéma du chemin aller/retour.

## Atelier pratique GNS3 — Configurer une route statique par défaut


**Scénario :** Un LAN utilisateur utilise R1 comme sortie par défaut vers R2 et le LAN serveur.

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
