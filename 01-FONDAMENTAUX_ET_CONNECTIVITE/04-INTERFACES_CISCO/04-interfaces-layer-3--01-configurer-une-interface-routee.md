**Niveau de difficulté : Junior**

# Lab — Configurer une interface de couche 3

## Objectif

Configurer une interface routée Cisco et distinguer son rôle d'un port L2
de commutateur.

## Manipulations

1. Sur un routeur de maquette, configurez G0/0 en `192.0.2.1/24` et
   `no shutdown`.
2. Confirmez l'adresse et l'état avec `show ip interface brief` et
   `show running-config interface gigabitEthernet0/0` si cette syntaxe est
   prise en charge.
3. Sur un commutateur L3 de laboratoire seulement, comparez un port routé
   configuré avec `no switchport` à une interface VLAN SVI. Vérifiez la
   disponibilité de la fonction sur le modèle avant de l'utiliser.
4. Connectez un hôte d'essai et vérifiez le ping vers la passerelle.

## Résultat attendu

Une interface L3 porte une adresse IP et participe au routage. Un port L2
appartient à un VLAN; il ne reçoit généralement pas d'adresse IP d'hôte sur
un switch L2.

## Remise

Remettez la configuration et une comparaison interface L2 / interface L3 /
SVI. N'appliquez aucune modification à un commutateur de production.

## Atelier pratique GNS3 — Lab : Configurer une interface de couche 3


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
