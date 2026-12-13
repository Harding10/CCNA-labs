**Niveau de difficulté : Junior**

# Lab — Découper un réseau IPv4 en sous-réseaux

## Objectif

Découper un réseau en sous-réseaux de taille égale et vérifier les limites de
chaque bloc.

## Mission

Un laboratoire reçoit `192.0.2.0/24` et doit créer quatre sous-réseaux de
même taille. Pour chaque réseau, calculez réseau, première et dernière adresse
hôte, broadcast et préfixe. Attribuez ensuite une adresse à une interface de
routeur et à un PC dans deux sous-réseaux distincts.

## Validation

1. Faites vos calculs sans simulateur, puis comparez avec une calculatrice
   CIDR ou un script local.
2. Configurez les deux interfaces du routeur et les hôtes dans Packet Tracer.
3. Vérifiez le ping local dans chaque sous-réseau.
4. Testez le ping inter-réseaux avant et après configuration du routage.

## Résultat attendu

Quatre blocs `/26` couvrent `192.0.2.0/24` sans chevauchement. Le ping
inter-réseaux nécessite un routeur avec une interface/passerelle appropriée
dans chacun des deux sous-réseaux.

## Remise

Remettez le tableau des quatre blocs, la topologie et les tests avant/après
routage. Les adresses utilisées sont réservées à la documentation.

## Atelier pratique GNS3 — Lab : Découper un réseau IPv4 en sous-réseaux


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
