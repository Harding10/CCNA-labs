**Niveau de difficulté : Intermédiaire**

# Énoncé pratique : bâtir un réseau routé

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Construire une topologie multi-routeur; comparer routage statique et OSPF; valider chemin primaire, panne et retour.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

Quatre routeurs R1–R2–R3 avec R4 optionnel pour un second chemin. LAN utilisateur derrière R1 `192.168.10.0/24`; LAN serveur derrière R3 `192.168.30.0/24`; liaisons R1–R2 `10.0.12.0/30`, R2–R3 `10.0.23.0/30`; R1–R4–R3 de secours `10.0.14.0/30`, `10.0.43.0/30`. Hôtes .10, passerelles .1. Tout reste dans Packet Tracer/GNS3 isolé.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. **Préparation.** Dessinez la topologie, attribuez les interfaces sans chevauchement et créez un tableau des préfixes, masques, interfaces, passerelles et Router IDs. Choisissez des interfaces réellement présentes dans votre image.
2. **Adressage.** Configurez les liens /30 et les deux LAN /24. Utilisez `show ip interface brief` et `ping` voisin pour vérifier chaque liaison avant d’ajouter le routage.
3. **Partie A — routes statiques.** Configurez les routes aller/retour de R1 à R3 via R2. Testez PC-A↔PC-B, consignez `show ip route` et `traceroute`. Ajoutez ensuite un chemin via R4 avec distance administrative plus élevée; interrompez le lien primaire uniquement dans la maquette et observez la route flottante.
4. **Partie B — OSPFv2.** Retirez proprement les statiques avant d’activer OSPF aire 0 sur les liens et LAN (LAN passifs). Définissez des Router IDs uniques. Vérifiez `show ip ospf neighbor`, `show ip route ospf` et les pings. Comparez la convergence après une panne contrôlée.
5. **Résultats et remise en état.** Documentez les écarts, restaurez les interfaces, sauvegardez une version statique et une version OSPF du projet. N’utilisez aucune adresse ou équipement d’un réseau de production.

## Vérification et résultats attendus

Tous les voisins attendus sont joignables, les routes retour existent, et les PC communiquent. Avec le scénario de secours, la route primaire doit céder au chemin à AD supérieure; sous OSPF, les routes O apparaissent après formation des adjacences. Les mesures de convergence dépendent du simulateur.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Rendre le fichier `.pkt` ou projet GNS3, schéma et plan IP, configurations, sorties de vérification, tableau comparatif statique/OSPF et chronologie de panne. Sans simulateur, fournir les configurations et résultats simulés.

## Atelier pratique GNS3 — Énoncé pratique : bâtir un réseau routé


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
