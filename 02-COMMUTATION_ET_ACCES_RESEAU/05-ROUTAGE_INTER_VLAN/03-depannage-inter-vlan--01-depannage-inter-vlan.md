**Niveau de difficulté : Intermédiaire**

# Dépanner une panne inter-VLAN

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

PC-A VLAN 10 192.0.2.10 GW .1; PC-B VLAN 20 198.51.100.20 GW .1; MLS avec deux SVIs .1.

## Configuration de départ

Préparer état nominal puis introduire un défaut choisi: retirer `ip routing` ou configurer PC-B avec GW erronée .254. Un défaut à la fois.

## Manipulations

1. Tester passerelle locale puis ping inter-VLAN.
2. Collecter `show vlan brief`, `show ip interface brief`, config SVI, `show ip route`.
3. Isoler défaut de configuration ou adressage.
4. Corriger minimalement et répéter les tests.

## Vérification et résultats attendus

Ports corrects, SVIs up/up, routage actif et routes connectées; pings réussis. Distinguer défaut de GW d’un défaut trunk.

## Livrable

Compte rendu étape par étape avec preuve, cause et changement minimal.

## Atelier pratique GNS3 — Dépanner une panne inter-VLAN


**Scénario :** Deux postes de VLAN différents doivent échanger via une passerelle, ce qui permet d’isoler une erreur de tag ou de routage.

### Topologie et mise en place

1. Ajoutez `PC-A — SW1 — R1 (IOSv)` et `PC-B — SW1`; utilisez VLAN 10 pour PC-A et VLAN 20 pour PC-B. Le lien SW1–R1 est trunk (router-on-a-stick).
2. Dans VPCS, définissez PC-A `ip 192.0.2.10/24 192.0.2.1`, PC-B `ip 198.51.100.10/24 198.51.100.1`; créez les VLANs et ports d’accès sur SW1.

### Configuration IOS / VPCS

```ios
SW1(config)# vlan 10
SW1(config-vlan)# exit
SW1(config)# vlan 20
SW1(config)# interface gi0/0
SW1(config-if)# switchport mode trunk
SW1(config)# interface gi0/1
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 10
SW1(config-if)# no shutdown
SW1(config)# interface gi0/2
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 20
SW1(config-if)# no shutdown
R1(config)# interface gi0/0
R1(config-if)# no shutdown
R1(config)# interface gi0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 192.0.2.1 255.255.255.0
R1(config)# interface gi0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 198.51.100.1 255.255.255.0
```

`show interfaces trunk`, `show vlan brief` et R1 `show ip interface brief` doivent montrer trunk/VLANs/sous-interfaces up; chaque VPCS pingue sa passerelle puis l’autre poste.

### Dépannage et remise à zéro

Dépannage : vérifiez VLAN autorisés/native cohérente, tag 802.1Q, encapsulation, passerelles et interfaces. Pour une page SVI, adaptez la passerelle à `interface vlan 10/20` et activez `ip routing`. Réinitialisez les sous-interfaces/VLANs après le test.
