**Niveau de difficulté : Junior**

# Lab — Convertir un masque IPv4 en préfixe

## Objectif

Convertir un masque décimal pointé en préfixe CIDR et déterminer le nombre
d'adresses du bloc.

## Exercices

Complétez puis vérifiez les lignes :

| Masque | Préfixe | Nombre total d'adresses |
|---|---:|---:|
| `255.255.255.0` | | |
| `255.255.255.128` | | |
| `255.255.255.192` | | |
| `255.255.255.252` | | |

Pour chaque masque, indiquez le nombre de bits réseau et de bits hôte.
Confirmez votre résultat avec une calculatrice IPv4 fiable, puis configurez
deux adresses de test dans Packet Tracer pour vérifier si elles appartiennent
au même réseau.

## Résultat attendu

Les préfixes sont `/24`, `/25`, `/26` et `/30`; le nombre total d'adresses
dans un bloc est `2^(32-préfixe)`. Le nombre d'hôtes utilisables dépend de
l'usage et n'est pas toujours le total moins deux (par exemple, `/31` a un
usage particulier sur les liens point-à-point).

## Remise

Remettez les conversions, les calculs et les tests de comparaison de réseau.

## Atelier pratique GNS3 — Lab : Convertir un masque IPv4 en préfixe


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
