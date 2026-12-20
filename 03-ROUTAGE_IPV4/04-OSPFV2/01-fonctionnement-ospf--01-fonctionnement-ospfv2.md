**Niveau de difficulté : Avancé**

# Découvrir le fonctionnement d’OSPFv2

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Activer un processus OSPF en aire 0; observer voisinage, LSDB et routes; comparer l’apprentissage dynamique aux routes statiques.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1 — R2 — R3 en chaîne, puis loopback sur chaque routeur. Transit R1–R2 `10.0.12.0/30`, R2–R3 `10.0.23.0/30`; loopbacks `192.168.1.1/32`, `192.168.2.1/32`, `192.168.3.1/32` respectivement. Aire unique 0.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Adressez les interfaces de transit et les loopbacks; validez l’état des interfaces. Configurez sur chaque routeur un Router ID unique et annoncez les seuls préfixes de la maquette:
```ios
R1(config)# router ospf 10
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 10.0.12.0 0.0.0.3 area 0
R1(config-router)# network 192.168.1.0 0.0.0.255 area 0
```
Configurez R2 avec les deux transits et sa loopback; configurez R3 avec le transit 10.0.23.0/30 et la loopback 192.168.3.0/24.
2. Observez `show ip ospf neighbor`, `show ip ospf database` et `show ip route ospf` sur les trois routeurs.
3. Testez un ping entre les loopbacks R1 et R3; ensuite débranchez logiquement le lien R1–R2 dans cette maquette si une route alternative a été construite, ou notez l’absence de chemin alternatif dans la chaîne.
4. Comparez les entrées O (routes OSPF) avec C (connected). Réactivez tout lien arrêté.

## Vérification et résultats attendus

Les voisins passent à FULL; la LSDB contient les annonces reçues et R1 apprend `192.168.3.1/32` avec code O (les loopbacks OSPF sont annoncées en /32 par défaut). Une chaîne sans chemin alternatif ne peut pas maintenir le trafic après rupture du seul lien.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Les extraits voisinage, LSDB et table OSPF de R1, plus un résumé du rôle des Hello, LSDB et calcul SPF.

## Atelier pratique GNS3 — Découvrir le fonctionnement d’OSPFv2


**Scénario :** Deux routeurs IOSv échangent un préfixe distant avec OSPFv2 aire 0; vérifiez voisinage et route apprise.

### Topologie et mise en place

1. Reliez R1 `Gi0/1` à R2 `Gi0/0` sur `10.0.12.0/30`; ajoutez un LAN `192.0.2.0/24` derrière R1 et `198.51.100.0/24` derrière R2.
2. Configurez interfaces, Router IDs uniques et OSPF aire 0 sur les trois préfixes.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# interface gi0/1
R1(config-if)# ip address 10.0.12.1 255.255.255.252
R1(config-if)# no shutdown
R1(config)# router ospf 1
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 192.0.2.0 0.0.0.255 area 0
R1(config-router)# network 10.0.12.0 0.0.0.3 area 0
R2(config)# interface gi0/0
R2(config-if)# ip address 10.0.12.2 255.255.255.252
R2(config-if)# no shutdown
R2(config)# interface gi0/1
R2(config-if)# ip address 198.51.100.1 255.255.255.0
R2(config-if)# no shutdown
R2(config)# router ospf 1
R2(config-router)# router-id 2.2.2.2
R2(config-router)# network 10.0.12.0 0.0.0.3 area 0
R2(config-router)# network 198.51.100.0 0.0.0.255 area 0
```

`show ip ospf neighbor` doit afficher FULL; `show ip route ospf` affiche le réseau LAN distant en `O`. VPCS avec passerelles .1 doivent réussir le ping inter-LAN.

### Dépannage et remise à zéro

Contrôlez les adresses, wildcard, aire et Router IDs avec `show ip interface brief`, `show ip protocols` et `show ip ospf neighbor`; retirez OSPF et restaurez la configuration après le test.
