**Niveau de difficulté : Intermédiaire**

# Lab — Vérifier l'adressage réseau d'une machine virtuelle

## Objectif

Identifier l'interface virtuelle, son adresse IP, sa passerelle et ses
voisins.

## Manipulations

1. Démarrez une VM Linux sur un réseau host-only ou réseau de lab.
2. Exécutez `ip link`, `ip address`, `ip route` et `ip neigh`.
3. Identifiez l'interface virtuelle et le serveur DHCP éventuel.
4. Pinguez la passerelle virtuelle. Si l'accès est prévu, testez ensuite
   seulement une adresse autorisée.
5. Comparez l'adresse de la VM à celle de l'hôte et vérifiez si elles sont
   dans le même réseau.

Ne changez pas le réseau de la VM de laboratoire vers une interface pontée
sans comprendre les services qui pourraient devenir accessibles au LAN.

## Résultat attendu

Les commandes donnent l'adressage, la route par défaut et les voisins. Un
échec de ping peut être dû à l'isolation ou à un pare-feu, pas uniquement à
une mauvaise IP.

## Remise

Joignez les sorties (en masquant toute information personnelle) et le schéma
hôte / hyperviseur / VM / réseau virtuel.

## Atelier pratique GNS3 — Lab : Vérifier l'adressage réseau d'une machine virtuelle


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
