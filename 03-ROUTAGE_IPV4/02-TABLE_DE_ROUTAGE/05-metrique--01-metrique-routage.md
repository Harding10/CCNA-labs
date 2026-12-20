**Niveau de difficulté : Intermédiaire**

# Observer l’effet d’une métrique OSPF

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Distinguer métrique et distance administrative; lire le coût OSPF; influencer le chemin préféré sans modifier les adresses.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1 et R2 reliés par deux chemins: chemin A, lien direct 10.0.12.0/30; chemin B, R1–R3–R2 sur 10.0.13.0/30 puis 10.0.32.0/30. Loopback R2 `192.168.20.1/32`. Toutes les interfaces de transit sont en aire 0.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Adressez les trois liaisons, créez la Loopback0 sur R2, puis activez OSPF processus 10 sur les trois routeurs en aire 0. Exemple à adapter aux interfaces:
```ios
R1(config)# router ospf 10
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 10.0.12.0 0.0.0.3 area 0
R1(config-router)# network 10.0.13.0 0.0.0.3 area 0
R2(config)# router ospf 10
R2(config-router)# router-id 2.2.2.2
R2(config-router)# network 10.0.12.0 0.0.0.3 area 0
R2(config-router)# network 10.0.32.0 0.0.0.3 area 0
```
Ajoutez sur R3 les deux réseaux qui le relient à R1 et R2; annoncez la loopback de R2.
2. Vérifiez les adjacences et le coût avec `show ip ospf neighbor`, `show ip ospf interface g0/0` et `show ip route 192.168.20.1`.
3. Sur R1, augmentez le coût du lien direct (interface appropriée): `ip ospf cost 50`. Vérifiez le chemin et la métrique totale annoncés; restaurez avec `no ip ospf cost`.
4. Si l’équipement n’a pas des débits cohérents, ajustez sur les deux extrémités ou utilisez explicitement les coûts pour rendre l’expérience reproductible.

## Vérification et résultats attendus

OSPF choisit le plus faible coût cumulé vers `192.168.20.1/32`. L’AD par défaut d’OSPF reste 110; la métrique OSPF compare des chemins appris par OSPF et ne se compare pas directement à l’AD d’une route statique.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Un diagramme du chemin avant/après, valeurs de coût interface et `show ip route`, avec une phrase séparant AD et métrique.

## Atelier pratique GNS3 — Observer l’effet d’une métrique OSPF


**Scénario :** Deux liens OSPF entre les mêmes routeurs offrent des coûts différents; vérifiez le chemin de métrique la plus basse.

### Topologie et mise en place

1. Créez `PC-A — R1 — R2 — PC-B`; R1–R2=`10.0.12.0/30` (.1/.2), LANs=`192.0.2.0/24` et `198.51.100.0/24` (.1 passerelles). VPCS : `PC-A> ip 192.0.2.10/24 192.0.2.1`; `PC-B> ip 198.51.100.10/24 198.51.100.1`.
2. Adressez `Gi0/0` LAN et `Gi0/1` transit sur chaque routeur, `no shutdown`; vérifiez les interfaces avant d’ajouter la route.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 10.0.12.1 255.255.255.252
R1(config-if)# no shutdown
R1(config)# interface gi0/1
R1(config-if)# ip address 10.0.13.1 255.255.255.252
R1(config-if)# ip ospf cost 100
R1(config-if)# no shutdown
R1(config)# router ospf 1
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 10.0.12.0 0.0.0.3 area 0
R1(config-router)# network 10.0.13.0 0.0.0.3 area 0
R2(config)# interface gi0/0
R2(config-if)# ip address 10.0.12.2 255.255.255.252
R2(config-if)# no shutdown
R2(config)# interface gi0/1
R2(config-if)# ip address 10.0.13.2 255.255.255.252
R2(config-if)# no shutdown
R2(config)# interface loopback0
R2(config-if)# ip address 198.51.100.1 255.255.255.255
R2(config)# router ospf 1
R2(config-router)# router-id 2.2.2.2
R2(config-router)# network 10.0.12.0 0.0.0.3 area 0
R2(config-router)# network 10.0.13.0 0.0.0.3 area 0
R2(config-router)# network 198.51.100.1 0.0.0.0 area 0
```

La route apparait avec code `S` et AD 50 dans `show ip route`; comparer seulement routes vers le même préfixe. Pour une comparaison de métriques, vérifiez `show ip protocols` dans le protocole concerné.

### Dépannage et remise à zéro

Dépannage : confirmez `show ip interface brief`, next-hop directement joignable, masque et route retour. Inspectez `show ip route`/`show ip route <préfixe>`; retirez les statiques `no ip route ...` avant de restaurer le projet.
