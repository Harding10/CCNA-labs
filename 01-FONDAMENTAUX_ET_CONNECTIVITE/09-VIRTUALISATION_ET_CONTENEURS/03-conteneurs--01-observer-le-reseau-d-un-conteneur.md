**Niveau de difficulté : Intermédiaire**

# Lab — Observer le réseau d'un conteneur local

## Objectif

Observer une interface et une adresse réseau dans un conteneur local sans
exposer de service au réseau externe.

## Manipulations

Avec Docker déjà installé et un accès autorisé :

1. Vérifiez la présence de l'outil avec `docker version`.
2. Démarrez une image de test connue en réseau bridge et ouvrez un shell
   (`docker run --rm -it alpine sh` si l'image est déjà disponible).
3. Dans le conteneur, utilisez `ip address` et `ip route` si ces outils sont
   présents; sinon, consignez précisément la limite de l'image.
4. Comparez les informations à celles de l'hôte. Terminez le conteneur avec
   `exit`.
5. N'ajoutez aucun port publié (`-p`) dans cet exercice.

## Résultat attendu

Le conteneur dispose généralement d'une interface dans un réseau virtuel et
d'une route via la passerelle bridge. Les détails dépendent du moteur et de
sa configuration.

## Remise

Fournissez les sorties de l'hôte et du conteneur et expliquez la différence
entre réseau de conteneur et interface physique.

## Atelier pratique GNS3 — Lab : Observer le réseau d'un conteneur local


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
