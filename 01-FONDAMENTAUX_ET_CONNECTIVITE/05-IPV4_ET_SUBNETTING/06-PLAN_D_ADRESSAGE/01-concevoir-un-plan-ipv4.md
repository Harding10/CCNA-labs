**Niveau de difficulté : Junior**

# Lab — Concevoir un plan d'adressage IPv4

## Objectif

Élaborer un plan lisible pour plusieurs segments en évitant les chevauchements
et en réservant les adresses d'infrastructure.

## Besoin

À partir du bloc de documentation `192.0.2.0/24`, prévoir trois LAN ayant
respectivement besoin de 50, 20 et 10 adresses hôtes, ainsi qu'un lien
point-à-point. Utilisez VLSM et laissez une marge de croissance lorsque le
bloc le permet.

## Travail demandé

Pour chaque segment, documentez :

- adresse réseau et préfixe;
- plage attribuable;
- broadcast, lorsqu'il s'applique;
- passerelle réservée;
- adresses de serveurs/infrastructure;
- nombre d'adresses restantes.

Vérifiez qu'aucun sous-réseau ne se chevauche. Configurez ensuite la
topologie proposée dans le lab IPv4/VLSM et testez les passerelles.

## Résultat attendu

Les plus grands besoins reçoivent d'abord les préfixes nécessaires. Le plan
identifie clairement les réservations et garde les passerelles dans leur
sous-réseau.

## Remise

Remettez le tableau d'adressage, le schéma et les pings vers les passerelles.
Les préfixes de documentation ne doivent pas être annoncés sur Internet.

## Atelier pratique GNS3 — Lab : Concevoir un plan d'adressage IPv4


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
