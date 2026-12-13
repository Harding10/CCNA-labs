**Niveau de difficulté : Intermédiaire**

# Raccorder une imprimante réseau dans un VLAN dédié

## Objectifs pédagogiques

Réaliser les opérations propres à la notion de ce dossier, expliquer les décisions de commutation/routage et interpréter les preuves observées.

## Prérequis et sécurité

Connaître Ethernet, IPv4 et la navigation IOS utiles au thème. Travailler exclusivement dans Packet Tracer, GNS3 ou une maquette isolée; ne pas relier l’exercice à Internet ou à un réseau de production. Les noms d’interfaces et certaines commandes varient selon le modèle; vérifier leur disponibilité avant usage.

## Topologie et adressage

VLAN 40; imprimante S1 Fa0/10 192.0.2.50/24, PC technicien Fa0/11 .11/24.

## Configuration de départ

Créer VLAN 40; les deux ports access VLAN 40; IP statique/réservée dans simulateur.

## Manipulations

1. Relever MAC/IP et vérifier absence de conflit dans plan de lab.
2. Configurer port et IP.
3. Pinguer et contrôler table MAC.
4. Simuler IP erronée puis corriger.
5. Décrire sans l’implémenter le contrôle d’accès inter-VLAN.

## Vérification et résultats attendus

Imprimante joignable dans le VLAN, port correct; VLAN seul n’est pas un filtrage inter-VLAN.

## Livrable

Inventaire actif (nom, port, VLAN, MAC, IP/masque/GW) et tests.

## Atelier pratique GNS3 — Raccorder une imprimante réseau dans un VLAN dédié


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
