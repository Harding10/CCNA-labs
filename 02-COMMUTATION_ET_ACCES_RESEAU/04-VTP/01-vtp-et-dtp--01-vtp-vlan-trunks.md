**Niveau de difficulté : Intermédiaire**

# Corrigé de laboratoire : VLAN, VTP et trunks

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

![Topologie du laboratoire VLAN, VTP et trunks](../../image/05-lab.png)

## Objectif

Créer les VLAN 10 et 20, les relier avec des trunks et utiliser R1 pour faire
communiquer les deux réseaux.

## Topologie et plan d’adressage

| VLAN | Nom | Réseau / masque | Passerelle |
|---|---|---|---|
| 10 | ENG | `10.10.10.0/24` (`255.255.255.0`) | `10.10.10.1` |
| 20 | SALE | `10.10.20.0/24` (`255.255.255.0`) | `10.10.20.1` |

| Équipement | VLAN | Adresse IP | Passerelle |
|---|---:|---|---|
| PC1 (ENG1) | 10 | `10.10.10.10/24` | `10.10.10.1` |
| PC2 (ENG2) | 10 | `10.10.10.11/24` | `10.10.10.1` |
| PC6 (ENG3) | 10 | `10.10.10.12/24` | `10.10.10.1` |
| PC3 (SALE1) | 20 | `10.10.20.10/24` | `10.10.20.1` |
| PC4 (SALE2) | 20 | `10.10.20.11/24` | `10.10.20.1` |
| PC5 (SALE3) | 20 | `10.10.20.12/24` | `10.10.20.1` |

Les étiquettes bleues de l’image indiquent les adresses des PC. Le tableau
donne les adresses complètes à configurer.

### Rôles VTP

- **SW1** est le serveur VTP. On y crée les VLAN.
- **SW2** est transparent. On y crée aussi les VLAN manuellement.
- **SW3** est client VTP. Il apprend les VLAN de SW1.

Les trois commutateurs utilisent le domaine `CCNA` et VTP version 2. Si votre
commutateur ne reconnaît pas `vtp version 2`, retirez cette commande partout.
Adaptez les noms de ports si ceux de votre simulateur sont différents.

## 1. Configurer SW1, serveur VTP

Branchements : `e0/0` vers SW2, `e0/1` vers PC5, `e0/2` vers PC1 et `e0/3`
vers PC2.

```text
enable
configure terminal
hostname SW1
vtp domain CCNA
vtp mode server
vtp version 2

vlan 10
 name ENG
vlan 20
 name SALE

interface e0/0
 switchport mode trunk
 no shutdown

interface e0/1
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown

interface range e0/2 - 3
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown

end
copy running-config startup-config
```

`interface range e0/2 - 3` applique les mêmes commandes aux deux ports.

## 2. Configurer SW2, mode transparent

Branchements : `e0/0` vers SW1, `e0/1` vers SW3, `e0/2` vers R1 `g1/0` et
`e0/3` vers R1 `g2/0`. Les VLAN sont créés manuellement sur SW2.

```text
enable
configure terminal
hostname SW2
vtp domain CCNA
vtp mode transparent
vtp version 2

vlan 10
 name ENG
vlan 20
 name SALE

interface range e0/0 - 1
 switchport mode trunk
 no shutdown

interface e0/2
 switchport mode access
 switchport access vlan 10
 no shutdown

interface e0/3
 switchport mode access
 switchport access vlan 20
 no shutdown

end
copy running-config startup-config
```

## 3. Configurer SW3, client VTP

Branchements : `e0/0` vers SW2, `e0/1` vers PC6, `e0/2` vers PC3 et `e0/3`
vers PC4. SW3 apprend les VLAN via VTP.

```text
enable
configure terminal
hostname SW3
vtp domain CCNA
vtp mode client
vtp version 2

interface e0/0
 switchport mode trunk
 no shutdown

interface e0/1
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown

interface range e0/2 - 3
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown

end
copy running-config startup-config
```

`interface range e0/2 - 3` configure ensemble les deux ports du VLAN 20.
On garde les ports de R1 séparés, car ils appartiennent à deux VLAN différents.
Les trunks sont configurés manuellement. Pour tester DTP, remplacez
`switchport mode trunk` aux deux extrémités par `switchport mode dynamic desirable`.
Deux ports `dynamic auto` ne forment généralement pas de trunk.

## 4. Configurer le routage sur R1

Le schéma montre deux liens entre R1 et SW2, un par VLAN. Configurez une
passerelle sur chaque interface. Vérifiez que les noms d’interfaces
correspondent à votre simulateur.

```text
enable
configure terminal
hostname R1

interface g1/0
 description Passerelle VLAN 10 ENG
 ip address 10.10.10.1 255.255.255.0
 no shutdown

interface g2/0
 description Passerelle VLAN 20 SALE
 ip address 10.10.20.1 255.255.255.0
 no shutdown

end
copy running-config startup-config
```

Si vous n’avez qu’un seul lien vers SW2, il faut configurer un trunk et des
sous-interfaces 802.1Q sur R1 à la place.

## 5. Configurer les PC

Sur chaque PC VPCS, entrez la commande correspondante :

```text
PC1> ip 10.10.10.10/24 10.10.10.1
PC2> ip 10.10.10.11/24 10.10.10.1
PC6> ip 10.10.10.12/24 10.10.10.1
PC3> ip 10.10.20.10/24 10.10.20.1
PC4> ip 10.10.20.11/24 10.10.20.1
PC5> ip 10.10.20.12/24 10.10.20.1
```

Vérifiez les adresses avec `show ip` sur chaque PC.

## 6. Vérifications

Sur SW1, SW2 et SW3 :

```text
show vlan brief
show interfaces trunk
show vtp status
```

Vous devez voir :

- Les VLAN 10 (`ENG`) et 20 (`SALE`) sont présents sur les trois
  commutateurs.
- Les liens SW1–SW2 et SW2–SW3 sont des trunks.
- SW1 est serveur VTP, SW2 transparent et SW3 client. Tous utilisent le
  domaine `CCNA`.

Sur R1 :

```text
show ip interface brief
```

Les deux interfaces doivent être `up/up`. Depuis PC1, testez la passerelle,
un PC du même VLAN, puis un PC de l’autre VLAN :

```text
PC1> ping 10.10.10.1
PC1> ping 10.10.10.11
PC1> ping 10.10.20.10
```

Les trois tests doivent réussir. En cas d’échec, vérifiez le VLAN du port, les
adresses IP, les passerelles et l’état des interfaces de R1. Si le premier
ping échoue, relancez-le après quelques secondes.

## Atelier pratique GNS3 — Corrigé de laboratoire : VLAN, VTP et trunks


**Scénario :** Deux switches de laboratoire doivent échanger ou isoler la base VLAN/VTP sans toucher à un réseau partagé.

### Topologie et mise en place

1. Reliez `S1 (IOSvL2) — S2 (IOSvL2)` en trunk sur `Gi0/0`; ajoutez un VPCS sur chaque extrémité. Vérifiez la version VTP supportée par l’image avec `show vtp status`.
2. Sur les deux switches, mettez le même domaine et définissez explicitement les rôles; pour une démo de DTP, le port voisin doit être compatible.

### Configuration IOS / VPCS

```ios
S1(config)# vtp domain LAB
S1(config)# vtp mode server
S1(config)# vlan 10
S1(config-vlan)# name USERS
S1(config)# interface gi0/0
S1(config-if)# switchport mode trunk
S2(config)# vtp domain LAB
S2(config)# vtp mode client
S2(config)# interface gi0/0
S2(config-if)# switchport mode trunk
```

`show vtp status`, `show vlan brief` et `show interfaces trunk` doivent confirmer domaine/rôle, VLAN 10 propagé et trunk actif (si l’image supporte cette version VTP).

### Dépannage et remise à zéro

Dépannage : contrôlez domaine, version/révision VTP, trunk et logs; ne connectez jamais ce domaine au LAN réel. Réinitialisez le projet GNS3 plutôt que de manipuler des numéros de révision sur des switches de production.
