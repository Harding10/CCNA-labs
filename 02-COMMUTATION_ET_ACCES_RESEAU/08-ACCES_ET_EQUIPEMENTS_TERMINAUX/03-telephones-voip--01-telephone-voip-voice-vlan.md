**Niveau de difficulté : Intermédiaire**

# Configurer un port pour téléphone IP et PC

## Objectifs pédagogiques

Réaliser les opérations propres à la notion de ce dossier, expliquer les décisions de commutation/routage et interpréter les preuves observées.

## Prérequis et sécurité

Connaître Ethernet, IPv4 et la navigation IOS utiles au thème. Travailler exclusivement dans Packet Tracer, GNS3 ou une maquette isolée; ne pas relier l’exercice à Internet ou à un réseau de production. Les noms d’interfaces et certaines commandes varient selon le modèle; vérifier leur disponibilité avant usage.

## Topologie et adressage

PC relié au téléphone puis S1 Fa0/5; VLAN data 10, voix 110; sous-réseaux 192.0.2.0/24 et 198.51.100.0/24.

## Configuration de départ

Créer VLAN 10/110; port `switchport mode access`, `switchport access vlan 10`, `switchport voice vlan 110`; annoncer par CDP/LLDP selon plateforme.

## Manipulations

1. Vérifier `show interfaces fa0/5 switchport`.
2. Connecter téléphone et PC.
3. Observer affectation VLAN; si disponible configurer DHCP/TFTP locaux de lab.
4. Tester data et voix séparément; documenter les services manquants.

## Vérification et résultats attendus

Port combine VLAN access data et voice; un appel exige aussi DHCP/TFTP/contrôleur, non fournis par switchport seul.

## Livrable

Schéma, config, sorties VLAN et services requis.

## Atelier pratique GNS3 — Configurer un port pour téléphone IP et PC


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
