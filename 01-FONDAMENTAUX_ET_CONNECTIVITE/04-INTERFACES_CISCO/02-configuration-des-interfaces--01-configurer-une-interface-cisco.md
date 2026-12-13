**Niveau de difficulté : Junior**

# Lab — Configurer une interface Cisco

## Objectif

Attribuer une adresse IPv4 à une interface routeur, l'activer et vérifier la
configuration.

## Topologie et adressage

Reliez PC-A à R1 G0/0. Configurez PC-A en `192.0.2.10/24` avec passerelle
`192.0.2.1`; ces adresses sont réservées au laboratoire.

## Configuration

```text
enable
configure terminal
interface GigabitEthernet0/0
 description LAB-PC-A
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
show ip interface brief
show running-config
```

Adaptez le nom de l'interface à votre modèle. Une interface de commutateur
L2 d'accès n'est pas configurée comme interface routée par cette recette.

## Tests

1. Confirmez que G0/0 est `up/up`.
2. Depuis PC-A, pinguez `192.0.2.1`.
3. Dans la maquette seulement, appliquez `shutdown`, observez l'état et
   l'échec du test, puis restaurez `no shutdown`.
4. Vérifiez à nouveau le ping et sauvegardez uniquement si l'exercice demande
   de conserver la configuration.

## Remise

Remettez la configuration d'interface, les sorties et les résultats des
tests avant/après.

## Atelier pratique GNS3 — Lab : Configurer une interface Cisco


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
