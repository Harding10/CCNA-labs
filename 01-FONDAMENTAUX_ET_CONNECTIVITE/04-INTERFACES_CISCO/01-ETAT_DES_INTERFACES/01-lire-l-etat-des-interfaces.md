**Niveau de difficulté : Junior**

# Lab — Lire l'état des interfaces Cisco

## Objectif

Distinguer état administratif, état physique et protocole de ligne sur un
routeur ou un commutateur Cisco.

## Manipulations

1. Sur R1, exécutez `show ip interface brief`; sur un switch, exécutez
   `show interfaces status`.
2. Relevez le nom, l'adresse IP (si applicable), l'état et le protocole.
3. Dans une maquette isolée, faites `shutdown` sur une interface de test,
   vérifiez le changement, puis restaurez `no shutdown`.
4. Comparez un port administrativement arrêté à un port dont le câble est
   déconnecté. Ne désactivez aucune interface de production.

## Résultat attendu

`administratively down` indique une interface arrêtée par configuration.
`down` ou `notconnect` peut correspondre à un problème de lien ou d'extrémité;
la sortie exacte varie selon l'équipement.

## Remise

Fournissez les sorties avant/après et indiquez quelle observation prouve
l'état administratif versus physique.

## Atelier pratique GNS3 — Lab : Lire l'état des interfaces Cisco


**Scénario :** Un routeur IOSv doit fournir une interface IPv4 fonctionnelle au poste de test.

### Topologie et mise en place

1. Créez `R1 (IOSv) — SW1 (IOSvL2) — PC-A (VPCS)`; notez les interfaces réelles via `show ip interface brief`.
2. Adressez l’interface LAN de R1, activez-la et attribuez au VPCS une adresse du même sous-réseau.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# description LAN-LAB
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
```

VPCS `ip 192.0.2.10/24 192.0.2.1`, `show ip`, `ping 192.0.2.1`; R1 `show ip interface brief` doit indiquer `up/up` et l’adresse prévue.

### Dépannage et remise à zéro

Dépannage : vérifiez port/link, `no shutdown`, masque/VLAN et compteurs `show interfaces gi0/0`. Enlevez l’IP avec `default interface gi0/0` ou restaurez la configuration initiale.
