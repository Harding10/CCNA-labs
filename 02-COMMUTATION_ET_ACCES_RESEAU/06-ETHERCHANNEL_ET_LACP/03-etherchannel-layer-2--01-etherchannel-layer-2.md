**Niveau de difficulté : Avancé**

# Créer un EtherChannel L2 en LACP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Objectifs pédagogiques

Réaliser les opérations propres à la notion de ce dossier, expliquer les décisions de commutation/routage et interpréter les preuves observées.

## Prérequis et sécurité

Connaître Ethernet, IPv4 et la navigation IOS utiles au thème. Travailler exclusivement dans Packet Tracer, GNS3 ou une maquette isolée; ne pas relier l’exercice à Internet ou à un réseau de production. Les noms d’interfaces et certaines commandes varient selon le modèle; vérifier leur disponibilité avant usage.

## Topologie et adressage

Deux switches L2 Fa0/23-24 reliés; Po1 trunk VLAN 10/20; hôtes VLAN 10 en 192.0.2.0/24.

## Configuration de départ

Sur membres des deux côtés: trunk cohérent et `channel-group 1 mode active`; Po1 `switchport mode trunk`, allowed VLAN 10,20; paramètres identiques.

## Manipulations

1. Créer VLAN et vérifier câblage.
2. Configurer membres et Po1.
3. Lire `show etherchannel summary`, `show lacp neighbor`, `show interfaces trunk`.
4. Pinguer hôtes; couper un membre, retester, puis le rétablir.

## Vérification et résultats attendus

Po1(SU) et membres (P) sur IOS usuels; VLAN autorisés sur Po1 et connectivité maintenue sur un membre.

## Livrable

Configuration membres/Po1 et sorties de validation/redondance.

## Atelier pratique GNS3 — Créer un EtherChannel L2 en LACP


**Scénario :** Deux switches sont reliés par deux liens parallèles; regroupez-les en LACP pour éviter une boucle et observer le port-channel.

### Topologie et mise en place

1. Ajoutez deux IOSvL2 `S1` et `S2`; reliez `Gi0/0`↔`Gi0/0` et `Gi0/1`↔`Gi0/1`. Ajoutez PC-A sur S1 et PC-B sur S2, dans le VLAN 10. Vérifiez les noms de ports.
2. Créez VLAN 10 sur les deux switches, configurez les ports d’accès des PC en VLAN 10, puis configurez les deux extrémités de façon identique :

### Configuration IOS / VPCS

```ios
S1(config)# vlan 10
S1(config-vlan)# exit
S1(config)# interface range gi0/0 - 1
S1(config-if-range)# switchport mode trunk
S1(config-if-range)# channel-group 1 mode active
S1(config)# interface port-channel 1
S1(config-if)# switchport mode trunk
S2(config)# vlan 10
S2(config-vlan)# exit
S2(config)# interface range gi0/0 - 1
S2(config-if-range)# switchport mode trunk
S2(config-if-range)# channel-group 1 mode active
S2(config)# interface port-channel 1
S2(config-if)# switchport mode trunk
```

`show etherchannel summary` doit afficher Po1 en `SU` (Layer 2) et les deux membres `P`; `show interfaces trunk` liste Po1. Les VPCS (par ex. `192.0.2.10/24` et `.20/24`) se pinguent.

### Dépannage et remise à zéro

Dépannage : mêmes ports, mode/trunk, VLAN et protocole LACP (`active`); inspectez `show etherchannel detail` et logs. Si IOSvL2 ne regroupe pas les liens, validez les capacités de l’image, ne forcez pas des commandes non prises en charge. Supprimez les groupes (`no channel-group 1`) aux deux côtés puis le Po1.
