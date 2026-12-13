**Niveau de difficulté : Junior**

# Lab — Lire une adresse IPv4

## Objectif

Identifier les quatre octets d'une IPv4 et vérifier si deux adresses
appartiennent au même sous-réseau avec un préfixe donné.

## Manipulations

Pour chaque paire, indiquez le réseau, l'adresse hôte et si les deux hôtes
sont dans le même sous-réseau :

| Hôte A | Hôte B | Préfixe |
|---|---|---|
| `192.0.2.10` | `192.0.2.200` | `/24` |
| `192.0.2.10` | `192.0.2.200` | `/25` |
| `198.51.100.10` | `198.51.101.10` | `/24` |

Ensuite, configurez la première paire dans Packet Tracer ou dans un simulateur
IP et vérifiez le résultat avec un ping. N'utilisez pas ces adresses sur un
réseau public : elles sont réservées à la documentation.

## Résultat attendu

Pour `/24`, les deux premières adresses de la première paire sont dans
`192.0.2.0/24`; pour `/25`, `.10` est dans `192.0.2.0/25` et `.200` dans
`192.0.2.128/25`. Les hôtes de la troisième paire sont dans des réseaux
différents en `/24`.

## Remise

Remettez les calculs, les pings et une explication de l'effet du préfixe.

## Atelier pratique GNS3 — Lab : Lire une adresse IPv4


**Scénario :** Deux postes d’un même LAN reçoivent des IPv4 planifiées; le test révèle l’effet du préfixe et de la passerelle.

### Topologie et mise en place

1. Ajoutez `R1 (IOSv) — SW1 (IOSvL2) — PC-A (VPCS) et PC-B (VPCS)` (IOSvL2 facultatif pour visualiser le port); placez les deux VPCS dans le même VLAN.
2. Pour un LAN de documentation, assignez PC-A `192.0.2.10/24`, PC-B `192.0.2.20/24`; utilisez `show ip` pour contrôler adresse et préfixe.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
```

```text
PC-A> ip 192.0.2.10/24 192.0.2.1
PC-B> ip 192.0.2.20/24 192.0.2.1
```

`PC-A> ping 192.0.2.20` doit recevoir des réponses; `show ip` confirme le masque. Pour illustrer un mauvais masque, modifiez-le temporairement puis rétablissez `/24`.

### Dépannage et remise à zéro

Dépannage : comparez réseau/préfixe, doublons IP et état des liens; `show mac address-table dynamic` sur SW1 doit apprendre les deux MAC après ping. Réinitialisez les VPCS avec `ip dhcp` ou fermez le projet.
