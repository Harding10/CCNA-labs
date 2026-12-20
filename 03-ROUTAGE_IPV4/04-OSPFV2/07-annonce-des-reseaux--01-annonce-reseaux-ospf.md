**Niveau de difficulté : Avancé**

# Contrôler les réseaux annoncés par OSPF

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Écrire correctement des wildcard masks; annoncer les liens nécessaires; rendre un LAN passif sans cesser de l’annoncer.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1 et R2 reliés sur `10.0.12.0/30`; R1 LAN `192.168.10.0/24`; R2 LAN `192.168.20.0/24`; hôtes .10. Les LAN sont annoncés mais ne doivent pas former de voisinage OSPF avec les PC.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez les interfaces et OSPF 10. Sur R1, utilisez le wildcard exact du /30 (`0.0.0.3`) pour le transit et `0.0.0.255` pour le LAN:
```ios
R1(config)# router ospf 10
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 10.0.12.0 0.0.0.3 area 0
R1(config-router)# network 192.168.10.0 0.0.0.255 area 0
R1(config-router)# passive-interface g0/1
```
Adaptez le nom de l’interface LAN. Sur R2, annoncez le transit et son LAN, et rendez aussi le LAN passif.
2. Sur R2, omettez délibérément l’annonce de son LAN `192.168.20.0/24`, puis observez `show ip route 192.168.20.0` depuis R1: le préfixe doit manquer. Ajoutez sur R2 `network 192.168.20.0 0.0.0.255 area 0`, puis vérifiez que R1 l’apprend. Répétez en omettant l’annonce du LAN de R1 et observez le manque de route retour sur R2.
3. Vérifiez `show ip protocols`, `show ip ospf interface brief`, `show ip ospf neighbor` et les routes O. Confirmez que les PC peuvent communiquer et qu’aucun voisin ne se forme sur LAN passif.

## Vérification et résultats attendus

Un wildcard est le complément du masque (pour /24, 0.0.0.255). Une interface passive continue d’annoncer son réseau mais n’envoie pas de Hello OSPF; l’adjacence se forme seulement sur le lien routeur-routeur.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Les sections `show ip protocols` et table OSPF, les wildcards employés, et les réseaux réellement annoncés avec leur statut passif.

## Atelier pratique GNS3 — Contrôler les réseaux annoncés par OSPF


**Scénario :** R1 doit annoncer son LAN aux voisins OSPF et ne pas envoyer de Hello inutilement sur le port terminal.

### Topologie et mise en place

1. Reliez R1 `Gi0/0` au LAN `192.0.2.0/24` (VPCS) et R1 `Gi0/1` à R2 `Gi0/0` sur `10.0.12.0/30`.
2. Configurez les interfaces, annoncez les préfixes dans aire 0 puis rendez le port LAN passif.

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
R1(config-router)# passive-interface gi0/0
R2(config)# interface gi0/0
R2(config-if)# ip address 10.0.12.2 255.255.255.252
R2(config-if)# no shutdown
R2(config)# router ospf 1
R2(config-router)# router-id 2.2.2.2
R2(config-router)# network 10.0.12.0 0.0.0.3 area 0
```

`show ip ospf neighbor` est FULL sur transit; `show ip route ospf` sur R2 contient `192.0.2.0/24`; sur R1 `show ip protocols` indique `Gi0/0` passive.

### Dépannage et remise à zéro

Vérifiez wildcard/aire, transit et passive-interface (passif n’empêche pas l’annonce du réseau). Retirez les commandes `passive-interface`/`router ospf 1` ou restaurez le snapshot.
