**Niveau de difficulté : Intermédiaire**

# Comparer des routes par distance administrative

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Comprendre que l’AD mesure la confiance relative d’une source; observer la route installée pour un préfixe identique; tester une route de secours flottante.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1 possède deux chemins vers `192.168.30.0/24`: R2 via 10.0.12.0/30 et R3 via 10.0.13.0/30. Les deux chemins sont isolés et indépendants; R2/R3 ont chacun une Loopback0 `192.168.30.1/24` (utilisez un seul répondant à la fois pour éviter les doublons).

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Créez les deux liaisons de transit (R1 .1, voisins .2), puis vérifiez leur état. Configurez une route principale de distance par défaut 1 et une route flottante de distance 10 vers le même préfixe:
```ios
R1(config)# ip route 192.168.30.0 255.255.255.0 10.0.12.2
R1(config)# ip route 192.168.30.0 255.255.255.0 10.0.13.2 10
R1# show ip route 192.168.30.0
```
2. La route statique via R2 devrait être installée. Désactivez uniquement l’interface de transit vers R2 (`interface g0/0`, `shutdown`) dans cette maquette; vérifiez que le chemin via R3 est présent si son next-hop reste joignable.
3. Réactivez l’interface primaire avec `no shutdown`. Observez le retour à l’AD 1. Comparez au besoin avec une route OSPF pour ce même préfixe (AD OSPF interne Cisco 110) dans une maquette séparée, sans supposer que métriques différentes remplacent l’AD.

## Vérification et résultats attendus

L’AD plus basse est préférée pour un même préfixe et une destination joignable. Une route flottante ne remplace la principale qu’après retrait de celle-ci. Une AD plus haute ne rend pas à elle seule un next-hop inaccessible utilisable.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Les captures des états primaire/secours (`show ip route`) et une explication de l’ordre de préférence statique 1, OSPF 110, statique configurée 10/200.

## Atelier pratique GNS3 — Comparer des routes par distance administrative


**Scénario :** R1 dispose de deux chemins indépendants vers le même LAN; la distance administrative détermine lequel est installé.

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
R1(config)# ip route 198.51.100.0 255.255.255.0 10.0.12.2 50
R1(config)# end
R1# show ip route 198.51.100.0
```

La route apparait avec code `S` et AD 50 dans `show ip route`; comparer seulement routes vers le même préfixe. Pour une comparaison de métriques, vérifiez `show ip protocols` dans le protocole concerné.

### Dépannage et remise à zéro

Dépannage : confirmez `show ip interface brief`, next-hop directement joignable, masque et route retour. Inspectez `show ip route`/`show ip route <préfixe>`; retirez les statiques `no ip route ...` avant de restaurer le projet.
