**Niveau de difficulté : Avancé**

# Choisir et modifier le Router ID OSPF

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Identifier les règles de sélection du Router ID; le fixer explicitement; mesurer l’effet d’une modification après redémarrage du processus.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1 et R2 sur `10.0.12.0/30`, R1 Loopback0 `1.1.1.1/32`, Loopback1 `11.11.11.11/32`; Router ID explicite prévu R1 `10.10.10.1`, R2 `10.10.10.2`. Aire 0.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez le lien et les loopbacks. Activez OSPF sur R1 sans `router-id`, puis observez `show ip ospf` et consignez l’ID retenu. (Sélection: commande explicite, sinon plus haute adresse de loopback active, sinon plus haute adresse IPv4 d’interface active au démarrage.)
2. Fixez explicitement les identifiants:
```ios
R1(config)# router ospf 10
R1(config-router)# router-id 10.10.10.1
R2(config)# router ospf 10
R2(config-router)# router-id 10.10.10.2
```
3. Si IOS a déjà démarré le processus, exécutez en mode privilégié `clear ip ospf process` et confirmez uniquement dans ce laboratoire isolé; sinon, redémarrez le processus selon l’émulateur. Vérifiez `show ip ospf` et `show ip ospf neighbor`.
4. Rendez la Loopback1 de R1 supérieure à Loopback0 et comparez: le Router ID explicite ne change pas. Retirez ensuite `router-id 10.10.10.1`, redémarrez OSPF et observez la nouvelle sélection.

## Vérification et résultats attendus

Le Router ID explicite l’emporte sur les adresses d’interface et nécessite généralement un redémarrage du processus pour être appliqué. Les deux routeurs doivent avoir des IDs uniques; un doublon empêche un voisinage correct.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Une table « situation / ID obtenu », commandes et sorties `show ip ospf` avant/après, et explication de l’unicité.

## Atelier pratique GNS3 — Choisir et modifier le Router ID OSPF


**Scénario :** Deux routeurs IOSv doivent élire des identifiants OSPF stables et annoncer une loopback distante, sans collision de Router ID.

### Topologie et mise en place

1. Reliez R1 `Gi0/0` à R2 `Gi0/0` sur `10.0.12.0/30` (.1/.2); ajoutez `Loopback0` sur R2 `192.0.2.2/32`.
2. Configurez OSPF, définissez des Router IDs uniques et vérifiez si le processus doit être relancé pour prendre en compte un changement.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 10.0.12.1 255.255.255.252
R1(config-if)# no shutdown
R1(config)# router ospf 1
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 10.0.12.0 0.0.0.3 area 0
R2(config)# interface gi0/0
R2(config-if)# ip address 10.0.12.2 255.255.255.252
R2(config-if)# no shutdown
R2(config)# interface loopback0
R2(config-if)# ip address 192.0.2.2 255.255.255.255
R2(config)# router ospf 1
R2(config-router)# router-id 2.2.2.2
R2(config-router)# network 10.0.12.0 0.0.0.3 area 0
R2(config-router)# network 192.0.2.2 0.0.0.0 area 0
```

`show ip ospf` affiche IDs `1.1.1.1`/`2.2.2.2`; `show ip ospf neighbor` FULL; R1 `show ip route ospf` contient `192.0.2.2/32`.

### Dépannage et remise à zéro

IDs dupliqués ou processus déjà démarré : corrigez `router-id`, puis `clear ip ospf process` et confirmez uniquement dans GNS3. Vérifiez aussi l’IP du lien et l’annonce Loopback0.
