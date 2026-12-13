**Niveau de difficulté : Junior**

# Lab — Vérifier un port de couche 2

## Objectif

Observer le rôle L2 d'un port de commutateur et le VLAN d'accès associé.

## Manipulations

1. Reliez PC-A à Fa0/1 dans une maquette.
2. Exécutez `show interfaces fa0/1 switchport` et `show vlan brief`.
3. Relevez le mode administratif/opérationnel et le VLAN d'accès.
4. Générez un ping local, puis observez l'apprentissage MAC avec
   `show mac address-table dynamic`.
5. Modifiez le VLAN d'accès uniquement dans la maquette; vérifiez que le
   port reste L2 et documentez l'effet sur l'appartenance réseau. Restaurez
   le VLAN initial après l'essai.

## Résultat attendu

Le port access commute des trames dans le VLAN configuré. Le rôle L2 se
vérifie dans la configuration switchport; une interface routeur dédiée se
configure différemment.

## Remise

Fournissez les sorties avant/après et la table MAC apprise.

## Atelier pratique GNS3 — Lab : Vérifier un port de couche 2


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
