**Niveau de difficulté : Intermédiaire**

# Lab — Tester la connectivité entre deux hôtes virtualisés

## Objectif

Vérifier si deux VM partagent le même réseau virtuel et peuvent communiquer.

## Manipulations

1. Créez deux VM Linux de test sur un réseau host-only commun, sans mode
   ponté.
2. Relevez leurs adresses, masques, interfaces et routes avec
   `ip address` et `ip route`.
3. Vérifiez que les adresses sont uniques et appartiennent au même sous-réseau.
4. Depuis la première VM, pinguez la seconde. Si le test échoue, vérifiez
   réseau virtuel sélectionné, état de l'interface et pare-feu local.
5. Détruisez ou arrêtez les VM de test conformément à votre hyperviseur.

## Résultat attendu

Deux VM sur le même segment virtuel et un plan IP cohérent peuvent communiquer
si ICMP n'est pas filtré. Une VM NAT et une VM host-only peuvent ne pas être
sur le même segment.

## Remise

Remettez les paramètres des deux VM, le nom du réseau virtuel et le résultat
du ping.

## Atelier pratique GNS3 — Lab : Tester la connectivité entre deux hôtes virtualisés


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
