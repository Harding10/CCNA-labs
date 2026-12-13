**Niveau de difficulté : Intermédiaire**

# Raccorder une appliance réseau dans un VLAN de transit

## Objectifs pédagogiques

Réaliser les opérations propres à la notion de ce dossier, expliquer les décisions de commutation/routage et interpréter les preuves observées.

## Prérequis et sécurité

Connaître Ethernet, IPv4 et la navigation IOS utiles au thème. Travailler exclusivement dans Packet Tracer, GNS3 ou une maquette isolée; ne pas relier l’exercice à Internet ou à un réseau de production. Les noms d’interfaces et certaines commandes varient selon le modèle; vérifier leur disponibilité avant usage.

## Topologie et adressage

PC VLAN 10 192.0.2.10/24; S1 Fa0/24 VLAN 100 transit vers R1 G0/0 192.0.2.1/24; réseau aval 198.51.100.0/24 simulé.

## Configuration de départ

Créer VLAN 10/100; port appliance access VLAN 100 si non taggé; IP/routes uniquement dans Packet Tracer/GNS3 isolé.

## Manipulations

1. Étiqueter interfaces inside/transit; confirmer câblage.
2. Configurer IP/route retour.
3. Tester voisin direct puis réseau aval; consulter ARP/routes.
4. Confirmer que l’interface outside ne rejoint aucun réseau réel.

## Vérification et résultats attendus

Port dans VLAN transit, adjacence et routes présentes; panne de route différenciée d’une panne L2.

## Livrable

Plan interfaces/VLAN/IP, routes, résultats et attestation d’isolation.

## Atelier pratique GNS3 — Raccorder une appliance réseau dans un VLAN de transit


**Scénario :** Une équipe doit isoler un équipement terminal virtuel (poste, VM, AP ou IoT) dans un VLAN et vérifier son accès au réseau local.

### Topologie et mise en place

1. Créez `VPCS (hôte simulé) — SW1 (IOSvL2)`; pour tester la segmentation, ajoutez un second VPCS sur `Gi0/1`. GNS3 ne fournit pas de radio Wi-Fi, d’hyperviseur/overlay, de téléphone, d’alimentation PoE ni de comportement IoT réel : ici le VPCS représente seulement un hôte Ethernet.
2. Sur le terminal VPCS, affectez `ip 192.0.2.10/24` (et `.20/24` au second), puis `show ip`. Utilisez les ports d’accès qui correspondent aux nœuds.

### Configuration IOS / VPCS

```ios
SW1# configure terminal
SW1(config)# vlan 30
SW1(config-vlan)# name TERMINAUX-LAB
SW1(config)# interface gi0/0
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 30
SW1(config-if)# no shutdown
SW1(config)# end
```

`show vlan brief` doit associer `Gi0/0` au VLAN 30; `show mac address-table dynamic` apprend le MAC après le ping. Deux hôtes du VLAN 30 communiquent sans routage.

### Dépannage et remise à zéro

Dépannage : confirmez port/VLAN/adresse et que les deux hôtes sont dans le même sous-réseau. Retirez le câble virtuel et le VLAN de test, ou restaurez le projet sauvegardé; n’interprétez pas ce test comme validation de Wi-Fi/PoE.
