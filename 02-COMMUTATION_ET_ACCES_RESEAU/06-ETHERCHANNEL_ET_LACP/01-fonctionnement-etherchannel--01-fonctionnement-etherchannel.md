**Niveau de difficulté : Avancé**

# Observer un EtherChannel redondant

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

S1/S2 reliés par Fa0/23-24; PC-A/PC-B VLAN 10, 192.0.2.10/.20.

## Configuration de départ

Départ: trunks homogènes sans agrégation; à l’étape 2, ajouter LACP `channel-group 1 mode active` aux deux côtés et trunk sur Po1.

## Manipulations

1. Avant agrégation, observer STP et lien redondant bloqué.
2. Agréger et vérifier `show etherchannel summary`, STP et `show interfaces port-channel 1 trunk`.
3. Lancer pings; couper un membre et constater continuité; reconnecter.
4. Expliquer le hachage de flux.

## Vérification et résultats attendus

Po1 up, membres bundlés; STP traite un lien logique; flux survit à la perte d’un membre. Agrégation n’implique pas que chaque flux utilise les deux liens.

## Livrable

Diagrammes avant/après, commandes et chronologie de bascule.

## Atelier pratique GNS3 — Observer un EtherChannel redondant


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
