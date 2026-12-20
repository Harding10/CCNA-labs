**Niveau de difficulté : Intermédiaire**

# Observer le transport de VLAN sur un trunk 802.1Q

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

S1-S2 sur Fa0/24 trunk; hôtes VLAN 10/20 répartis; réseaux 192.0.2.0/24 et 198.51.100.0/24.

## Configuration de départ

Créer les VLAN des deux côtés; ports PC access; Fa0/24 des deux côtés `switchport mode trunk`; garder la native VLAN identique.

## Manipulations

1. Vérifier `show interfaces trunk` et `show vlan brief`.
2. Pinguer les hôtes pairs dans chaque VLAN à travers trunk.
3. Observer en Simulation Mode le tag sur lien inter-switch, pas sur access.
4. Expliquer le rôle de la native VLAN.

## Vérification et résultats attendus

Hôtes du même VLAN communiquent à travers trunk; VLAN distincts restent isolés sans routage.

## Livrable

Schéma trames access/trunk, sorties et matrice des pings par VLAN.

## Atelier pratique GNS3 — Observer le transport de VLAN sur un trunk 802.1Q


**Scénario :** Deux switches transportent le VLAN 10 entre leurs ports d’accès; un trunk 802.1Q est testé puis son VLAN autorisé est contrôlé.

### Topologie et mise en place

1. Dans GNS3, reliez `S1 (IOSvL2) Gi0/0 — Gi0/0 S2 (IOSvL2)`; connectez PC-A à S1 `Gi0/1` et PC-B à S2 `Gi0/1`.
2. Créez VLAN 10 sur les deux switches; configurez VPCS `192.0.2.10/24` et `.20/24`. Si les noms d’interfaces diffèrent, adaptez les commandes à `show interfaces status`.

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

Sur les deux switches, `show interfaces trunk` doit lister `Gi0/0` et VLAN 10 en forwarding/allowed; `show vlan brief` confirme ports d’accès. Les VPCS se pinguent à travers le trunk.

### Dépannage et remise à zéro

En cas d’échec, comparez trunk/allowed VLAN, VLAN présent aux deux extrémités, port d’accès et état des liens (`show interfaces status`). Réautorisez VLAN 10 ou restaurez la config initiale; la commande encapsulation dot1q peut être absente sur IOSvL2, donc ne l’ajoutez pas.
