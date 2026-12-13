**Niveau de difficulté : Intermédiaire**

# Corrigé — Segmentation VLAN et trunk

## Objectifs pédagogiques

Réaliser les opérations propres à la notion de ce dossier, expliquer les décisions de commutation/routage et interpréter les preuves observées.

## Prérequis et sécurité

Connaître Ethernet, IPv4 et la navigation IOS utiles au thème. Travailler exclusivement dans Packet Tracer, GNS3 ou une maquette isolée; ne pas relier l’exercice à Internet ou à un réseau de production. Les noms d’interfaces et certaines commandes varient selon le modèle; vérifier leur disponibilité avant usage.

## Topologie et adressage

Deux switches S1/S2, hôtes VLAN 10 (192.0.2.0/24) et VLAN 20 (198.51.100.0/24), passerelles .1; trunk; route-on-a-stick ou MLS.

## Configuration de départ

Créer VLAN 10/20; ports PC access; trunks autorisent 10,20; routeur: sous-interfaces `encapsulation dot1Q 10/20`; ou MLS: SVIs .1 et `ip routing`.

## Manipulations

1. État fautif: VLAN 20 retiré de la liste d’un trunk. 2. Tester pings; noter VLAN 10 ok/VLAN 20 en échec. 3. Collecter show VLAN/trunk/IP/routes des deux côtés. 4. Ajouter VLAN 20 à la liste sur les deux trunks; retester. 5. Sauvegarder état final de maquette.

## Vérification et résultats attendus

VLAN présents, trunk up et VLAN 10/20 autorisés; passerelles/routage configurés; cause: allowed-list incomplète/asymétrique.

## Livrable

Schéma final, configs clés, sorties avant-après, matrice des pings. Complète l’énoncé `../ENONCES/01-lab-segmentation-vlan-trunk.md`.

## Atelier pratique GNS3 — Corrigé — Segmentation VLAN et trunk


**Scénario :** Deux postes du VLAN 10 doivent rester dans le même domaine L2 à travers un trunk entre deux switches; un VLAN non autorisé sert de panne contrôlée.

### Topologie et mise en place

1. Reliez `PC-A — S1 (IOSvL2) — S2 (IOSvL2) — PC-B` avec port inter-switch `Gi0/0` et ports d’accès `Gi0/1`.
2. Configurez VPCS `192.0.2.10/24` et `192.0.2.20/24`; aucune passerelle n’est requise.

### Configuration IOS / VPCS

```ios
S1(config)# vlan 10
S1(config-vlan)# exit
S1(config)# interface gi0/0
S1(config-if)# switchport mode trunk
S1(config-if)# switchport trunk allowed vlan 10
S1(config)# interface gi0/1
S1(config-if)# switchport mode access
S1(config-if)# switchport access vlan 10
S2(config)# vlan 10
S2(config-vlan)# exit
S2(config)# interface gi0/0
S2(config-if)# switchport mode trunk
S2(config-if)# switchport trunk allowed vlan 10
S2(config)# interface gi0/1
S2(config-if)# switchport mode access
S2(config-if)# switchport access vlan 10
```

`show interfaces trunk` doit lister VLAN 10 et `show vlan brief` les ports d’accès; PC-A pingue PC-B. Retirez temporairement VLAN 10 de la liste autorisée d’un côté : le ping échoue, puis rétablissez-le.

### Dépannage et remise à zéro

Vérifiez l’existence VLAN, trunk, allowed list et ports d’accès aux deux extrémités. Remettez `switchport trunk allowed vlan 10` et restaurez les ports/projet après le test.
