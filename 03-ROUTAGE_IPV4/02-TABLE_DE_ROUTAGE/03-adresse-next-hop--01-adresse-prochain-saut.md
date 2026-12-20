**Niveau de difficulté : Intermédiaire**

# Interpréter l’adresse de prochain saut

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Lire un next-hop dans une route; vérifier qu’il est récursivement joignable; comparer une route par next-hop à une route par interface.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1 — R2 via 10.0.12.0/30; R2 possède Loopback0 192.168.20.1/24. R1 G0/0 `10.0.12.1/30`, R2 G0/0 `10.0.12.2/30`. Une liaison Ethernet rend visible la résolution ARP.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez et activez le lien, puis créez `R2 Loopback0 192.168.20.1/24`. Vérifiez d’abord que R1 peut joindre 10.0.12.2.
2. Ajoutez sur R1 une route utilisant le prochain saut:
```ios
R1(config)# ip route 192.168.20.0 255.255.255.0 10.0.12.2
R1# show ip route 192.168.20.0
R1# show ip cef 192.168.20.1
```
3. Lancez un ping vers `192.168.20.1`, puis `show ip arp`. Le next-hop 10.0.12.2 doit être résolu sur le lien, contrairement à la destination distante.
4. Enregistrez puis remplacez (ne cumulez pas) la route par une route de sortie Ethernet: `no ip route 192.168.20.0 255.255.255.0 10.0.12.2`, puis `ip route 192.168.20.0 255.255.255.0 g0/0`. Comparez CEF/ARP; sur un Ethernet multi-accès, cette forme peut déclencher une résolution ARP pour chaque destination. Revenez ensuite à la forme next-hop.

## Vérification et résultats attendus

Avec le next-hop, IOS doit pouvoir résoudre 10.0.12.2 par une route connectée. Une route de sortie seule sur Ethernet peut multiplier les entrées ARP; sur un lien point-à-point, elle est non ambiguë.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Les deux commandes de route testées, les sorties de route/CEF/ARP et une explication de la récursion et des limites de l’interface seule.

## Atelier pratique GNS3 — Interpréter l’adresse de prochain saut


**Scénario :** Deux routeurs IOSv relient le LAN `192.0.2.0/24` au LAN `198.51.100.0/24`; PC-A doit joindre PC-B en suivant la route pertinente au sujet.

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
