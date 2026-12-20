**Niveau de difficulté : Avancé**

# Comparer LSDB OSPF et table de routage

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Distinguer base de données topologique et routes installées; interpréter code O/AD/métrique; vérifier une route vers une destination.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1—R2—R3 en aire 0; transits `10.0.12.0/30`, `10.0.23.0/30`; Loopback R3 `192.168.30.1/32`, loopbacks distinctes sur R1/R2. OSPF annonce les liens et loopbacks.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez les adresses, Router IDs uniques et OSPF en aire 0 sur les trois routeurs. Vérifiez les adjacences FULL et l’annonce de la loopback R3.
2. Sur R1, comparez les commandes:
```ios
R1# show ip ospf database
R1# show ip route ospf
R1# show ip route 192.168.30.1
R1# show ip protocols
```
3. Repérez l’annonce de type Router-LSA dans la LSDB, puis l’entrée installée marquée O dans la table de routage. Notez next-hop, interface de sortie et métrique. Faites un ping/traceroute vers `192.168.30.1`.
4. Retirez temporairement l’annonce de la loopback sur R3 (`router ospf 10` puis `no network ...` correspondant) et observez l’effet sur la LSDB et la table; rétablissez-la. Évitez de supprimer le lien de contrôle par erreur.

## Vérification et résultats attendus

La LSDB contient les informations OSPF reçues, tandis que la table ne conserve que le meilleur chemin installable par destination. La loopback est annoncée en /32 par défaut; la route apparaît en O avec AD par défaut 110 et coût OSPF. Une entrée LSDB ne garantit pas toujours une route installée.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Les sorties LSDB/table annotées et un tableau de la route vers 192.168.30.0: code, AD, métrique, next-hop, interface.

## Atelier pratique GNS3 — Comparer LSDB OSPF et table de routage


**Scénario :** Suivez un préfixe du processus OSPF jusqu’à son installation dans la table IPv4 et comparez la métrique/coût.

### Topologie et mise en place

1. Construisez R1—R2 avec transit `10.0.12.0/30`; créez sur R2 `Loopback0 198.51.100.1/24`.
2. Activez OSPF aire 0 et relevez LSDB, route OSPF et table globale sur R1.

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
R2(config-if)# ip address 198.51.100.1 255.255.255.0
R2(config)# router ospf 1
R2(config-router)# router-id 2.2.2.2
R2(config-router)# network 10.0.12.0 0.0.0.3 area 0
R2(config-router)# network 198.51.100.0 0.0.0.255 area 0
```

R1 `show ip ospf database` contient le LSA; `show ip route ospf` et `show ip route 198.51.100.0` affichent `O` avec next-hop `10.0.12.2`; `show ip ospf neighbor` FULL.

### Dépannage et remise à zéro

Si LSA absent, contrôlez réseau/wildcard et `show ip protocols`; si LSA présent sans route, vérifiez calcul/installation et préfixe. Retirez `router ospf 1` et la loopback de test à la fin.
