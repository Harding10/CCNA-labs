# Lab 03 — Exclusions DHCP et hôtes à adresse fixe

<div align="center">
  <img src="https://img.shields.io/badge/LAB-03-2563EB?style=for-the-badge" alt="Lab 03">
  <img src="https://img.shields.io/badge/NIVEAU-INTERM%C3%89DIAIRE-D97706?style=for-the-badge" alt="Niveau intermédiaire">
  <img src="https://img.shields.io/badge/DOMAINE-DHCP-7C3AED?style=for-the-badge" alt="Domaine dhcp">
</div>

**Niveau : Intermédiaire**

## Objectif

Sur un LAN à 3 switches, protéger les adresses fixes d'un serveur et d'une imprimante avec des exclusions DHCP, pendant que les PC reçoivent leur adresse automatiquement. Le trafic passe par un trunk jusqu'à R1 (router-on-a-stick).

## Scénario professionnel

Vous êtes administrateur réseau dans une PME équipée de trois switches (`SW-CORE`, `SW-1` et `SW-2`) reliés en trunk au routeur `R1` (`192.0.2.1/24`). Le VLAN 10 (`BUREAU`) accueille à la fois des postes en DHCP (`PC-1`, `PC-2`, `PC-3`) et des équipements critiques à adresse fixe (`SRV-FICHIERS` en `.10` et `IMPRIMANTE` en `.20`) qu'il faut absolument protéger contre tout conflit d'adresse.

Votre mission consiste à :

1. Configurer les trunks 802.1Q et les ports d'accès du VLAN 10 sur `SW-CORE`, `SW-1` et `SW-2`.
2. Mettre en place la sous-interface `FastEthernet0/0.10`, les exclusions et le pool DHCP `BUREAU` sur `R1`.
3. Configurer les adresses statiques de `SRV-FICHIERS` et `IMPRIMANTE`, puis récupérer les baux sur les trois PC.
4. Vérifier l'absence de chevauchement dans `show ip dhcp binding` et la joignabilité complète sur l'ensemble du LAN.

## Topologie

```text
                         R1 (f0/0.10)
                              │ (f0/0)
                              │
                         (e0/0)
                         SW-CORE
                  (e0/1)        (e0/2)
                     │              │
                  (e0/0)        (e0/0)
                   SW-1            SW-2
              (e0/1) (e0/2)  (e0/1) (e0/2) (e0/3)
               PC-1   SRV-FIC   PC-2  IMPRIM.  PC-3
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0.10 | `192.0.2.1/24` (VLAN 10) |
| SRV-FICHIERS | e0 | `192.0.2.10/24` (fixe) |
| IMPRIMANTE | e0 | `192.0.2.20/24` (fixe) |
| PC-1, PC-2, PC-3 | e0 | DHCP |

Pool : `192.0.2.100` à `192.0.2.149`. Exclusions : `.1` à `.99` (R1 et adresses fixes) et `.150` à `.254`.

## Prérequis

[Lab 01](lab-01-junior-dhcp-simple.md) et [lab 02](lab-02-junior-dhcp-options-bail.md).

## Configuration

### SW-CORE

```text
enable
configure terminal
hostname SW-CORE
vlan 10
 name BUREAU
exit
interface range Ethernet0/0 - 2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
end
write memory
```

Si ton image refuse `switchport trunk encapsulation dot1q` (elle n'existe pas sur tous les switches), ignore l'erreur et continue.

### SW-1

```text
enable
configure terminal
hostname SW-1
vlan 10
 name BUREAU
exit
interface Ethernet0/0
 description TRUNK-VERS-SW-CORE
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
exit
interface range Ethernet0/1 - 2
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
end
write memory
```

### SW-2

```text
enable
configure terminal
hostname SW-2
vlan 10
 name BUREAU
exit
interface Ethernet0/0
 description TRUNK-VERS-SW-CORE
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
exit
interface range Ethernet0/1 - 3
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 no shutdown
exit
interface FastEthernet0/0.10
 description PASSERELLE-BUREAU
 encapsulation dot1Q 10
 ip address 192.0.2.1 255.255.255.0
exit
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp excluded-address 192.0.2.150 192.0.2.254
ip dhcp pool BUREAU
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
 lease 0 2
end
write memory
```

### Hôtes à adresse fixe (console VPCS)

```text
SRV-FICHIERS> ip 192.0.2.10/24 192.0.2.1
SRV-FICHIERS> save
IMPRIMANTE> ip 192.0.2.20/24 192.0.2.1
IMPRIMANTE> save
```

### PC-1, PC-2, PC-3

```text
PC-1> ip dhcp
PC-2> ip dhcp
PC-3> ip dhcp
```

## Vérification

1. `show ip` sur chaque PC : adresses `192.0.2.100`, `.101`, `.102` (l'ordre dépend de qui demande en premier), passerelle `192.0.2.1`.
2. Sur R1 : `show ip dhcp binding` : trois baux, aucun ne vaut `.10` ni `.20`.
3. Sur R1 : `show ip dhcp pool` : `Leased addresses` vaut 3.
4. Depuis PC-1 : `ping 192.0.2.10`, `ping 192.0.2.20` et `ping 192.0.2.1` répondent (les trames traversent SW-1, SW-CORE puis SW-2).

### Pour aller plus loin (facultatif) : le conflit d'adresse

1. Sur IMPRIMANTE, prends temporairement une adresse du pool : `ip 192.0.2.100/24 192.0.2.1`.
2. Sur PC-1 : `ip dhcp -x` puis `ip dhcp`. R1 teste l'adresse avant de l'offrir : PC-1 reçoit `192.0.2.101`.
3. Sur R1 : `show ip dhcp conflict` liste `192.0.2.100`.
4. Remets IMPRIMANTE à `192.0.2.20/24` et vide la liste avec `clear ip dhcp conflict *`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Aucun PC n'obtient d'adresse | `show interfaces trunk` sur SW-CORE : le VLAN 10 est-il autorisé et actif ? `show ip interface brief` sur R1 : f0/0.10 est-elle `up up` ? |
| Seuls les PC d'un switch échouent | Le trunk de ce switch vers SW-CORE (`show interfaces trunk`), puis le VLAN du port (`show vlan brief`). |
| Un hôte fixe reçoit une adresse du pool | Vérifie ses ports en VLAN 10 et l'adresse fixe (`show ip` sur le VPCS). |

## Remise à zéro

Sur les PC : `ip dhcp -x`. Sur R1 : `clear ip dhcp binding *`.

**Suite : [lab 04](lab-04-intermediaire-dhcp-deux-vlan.md).**
