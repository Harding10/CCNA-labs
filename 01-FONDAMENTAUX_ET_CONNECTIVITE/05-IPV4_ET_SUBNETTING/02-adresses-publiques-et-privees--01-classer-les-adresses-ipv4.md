**Niveau de difficulté : Junior**

# Lab — Classer les adresses IPv4

## Objectif

Reconnaître les plages privées et les blocs réservés à la documentation, puis
éviter de confondre adresse privée, publique et spéciale.

## Manipulations

Classez les adresses suivantes à l'aide des plages définies par les standards :

- `10.2.3.4`
- `172.20.1.10`
- `192.168.10.5`
- `192.0.2.10`
- `198.51.100.10`
- `203.0.113.8`
- `8.8.8.8`
- `169.254.10.20`

Complétez le tableau :

| Adresse | Catégorie | Routable publiquement ? | Usage attendu |
|---|---|---|---|
| | | | |

## Résultat attendu

Les plages RFC 1918 (`10/8`, `172.16/12`, `192.168/16`) sont privées. Les
réseaux `192.0.2.0/24`, `198.51.100.0/24` et `203.0.113.0/24` sont réservés
à la documentation; `169.254.0.0/16` est link-local. Une adresse privée
nécessite généralement une traduction ou un routage privé pour accéder à
l'Internet.

## Remise

Remettez le tableau avec les références utilisées et indiquez pourquoi les
adresses de documentation sont adaptées aux exemples de laboratoire.

## Atelier pratique GNS3 — Lab : Classer les adresses IPv4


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
