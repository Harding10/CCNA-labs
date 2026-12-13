**Niveau de difficulté : Junior**

# Lab — Dépanner une configuration IPv4

## Objectif

Localiser une erreur d'adresse, de masque ou de passerelle en utilisant des
tests successifs.

## Maquette

Utilisez un PC `192.0.2.10/24`, une passerelle R1 `192.0.2.1/24` et un
serveur distant `198.51.100.10/24` derrière une deuxième interface routeur.

## Pannes contrôlées

Dans Packet Tracer seulement, injectez une panne à la fois :

1. Mauvaise adresse IP sur le PC.
2. Masque `/25` à la place du `/24` prévu.
3. Passerelle absente ou incorrecte.
4. Interface de routeur administrativement arrêtée.

Pour chaque cas, testez dans l'ordre : adresse locale, ping passerelle,
`show ip interface brief`, puis ping distant. Rétablissez le paramètre avant
le test suivant.

## Résultat attendu

Le ping local, la passerelle et la destination distante testent des portions
différentes du chemin. Une passerelle incorrecte peut laisser fonctionner la
communication locale tout en empêchant l'accès aux autres réseaux.

## Remise

Complétez le tableau panne / premier test qui échoue / cause / correction et
joignez les sorties de commandes utiles.

## Atelier pratique GNS3 — Lab : Dépanner une configuration IPv4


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
