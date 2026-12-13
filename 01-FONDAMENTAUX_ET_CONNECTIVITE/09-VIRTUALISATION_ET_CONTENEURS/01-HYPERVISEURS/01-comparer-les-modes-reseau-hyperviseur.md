**Niveau de difficulté : Intermédiaire**

# Lab — Comparer les modes réseau d'un hyperviseur

## Objectif

Comparer les modes réseau isolé, NAT et ponté sans connecter une maquette
incomplète à un réseau tiers.

## Manipulations

Sur une VM de test sans données importantes :

1. Relevez le mode réseau de l'adaptateur virtuel.
2. En mode isolé/host-only, vérifiez l'adresse, la route et les hôtes que la
   VM peut joindre.
3. En mode NAT, testez la passerelle virtuelle et un service autorisé.
4. N'utilisez le mode ponté que sur un réseau qui vous appartient ou avec
   autorisation; vérifiez d'abord DHCP et la politique locale.
5. Comparez qui fournit l'adressage, où se situe la passerelle et si les
   autres équipements du LAN voient la VM.

## Résultat attendu

Le mode isolé limite les connexions au segment virtuel; NAT masque souvent
les VM derrière l'hôte; le mode ponté place la VM sur le LAN physique. Les
noms et comportements diffèrent selon l'hyperviseur.

## Remise

Remettez un tableau mode / adressage / connectivité / précaution.

## Atelier pratique GNS3 — Lab : Comparer les modes réseau d'un hyperviseur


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
