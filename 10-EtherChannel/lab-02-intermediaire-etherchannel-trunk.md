# Lab 02 — EtherChannel en trunk avec deux VLAN

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ETHERCHANNEL-7C3AED?style=for-the-badge" alt="Domaine etherchannel">
</div>

**Niveau : Intermédiaire**

## Objectif

Transporter les VLAN 10 et 20 sur un seul lien logique composé de deux câbles, et vérifier que les deux VLAN traversent le canal.

## Scénario professionnel

Vous êtes administrateur réseau et vous consolidez l'interconnexion SW1–SW2 portant les VLAN 10 (`192.0.2.0/24`) et 20 (`198.51.100.0/24`). Pour gagner en débit et en tolérance aux pannes, vous devez agréger `e0/0` et `e0/1` dans un EtherChannel LACP (`Port-channel1`) configuré en trunk 802.1Q.

Votre mission consiste à :

1. Créer les VLAN 10 et 20 et affecter les ports des PC-1 à PC-4.
2. Agréger `e0/0-1` en LACP (`mode active`) et configurer `Port-channel1` en trunk pour les VLAN 10 et 20.
3. Vérifier `show etherchannel summary`, `show interfaces trunk` et `show etherchannel load-balance`.
4. Valider les pings des deux VLAN, puis vérifier leur maintien après arrêt temporaire de `e0/1`.

## Topologie

```text
PC-1 (V10) ─(e0/2)┐       ┌───(e0/0)────(e0/0)───┐       ┌(e0/2)─ PC-2 (V10)
                   SW1 ────┤                         ├──── SW2
PC-3 (V20) ─(e0/3)┘       └───(e0/1)────(e0/1)───┘       └(e0/3)─ PC-4 (V20)
```

| Équipement | Adresse | VLAN |
|---|---|---|
| PC-1 | `192.0.2.10/24` | 10 |
| PC-2 | `192.0.2.11/24` | 10 |
| PC-3 | `198.51.100.10/24` | 20 |
| PC-4 | `198.51.100.11/24` | 20 |

## Prérequis

[Lab 01](lab-01-junior-lacp-simple.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
vlan 20
 name INVITES
exit
interface range Ethernet0/0 - 1
 description MEMBRE-PO1
 channel-group 1 mode active
 no shutdown
exit
interface Port-channel1
 description TRUNK-VERS-SW2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
exit
interface Ethernet0/2
 description PC-1
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface Ethernet0/3
 description PC-3
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
end
write memory
```

### SW2

```text
enable
configure terminal
hostname SW2
vlan 10
 name BUREAU
vlan 20
 name INVITES
exit
interface range Ethernet0/0 - 1
 description MEMBRE-PO1
 channel-group 1 mode active
 no shutdown
exit
interface Port-channel1
 description TRUNK-VERS-SW1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
exit
interface Ethernet0/2
 description PC-2
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface Ethernet0/3
 description PC-4
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
end
write memory
```

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

### PC

```text
PC-1> ip 192.0.2.10/24
PC-2> ip 192.0.2.11/24
PC-3> ip 198.51.100.10/24
PC-4> ip 198.51.100.11/24
```

## Vérification

1. `show etherchannel summary` sur SW1 : `Po1(SU)` avec `e0/0(P)` et `e0/1(P)`, protocole `LACP`.
2. `show interfaces trunk` sur SW1 : `Po1`, VLAN `10,20` autorisés et actifs.
3. `PC-1> ping 192.0.2.11 -c 2` et `PC-3> ping 198.51.100.11 -c 2` : succès.
4. Sur SW1 : `show etherchannel 1 port-channel` : état du canal, ports membres, et mode de répartition.
5. Sur SW1 : `show etherchannel load-balance` : la méthode de répartition du trafic entre les câbles (par défaut : adresses source et destination).
6. Coupe un câble (`shutdown` sur `e0/1` de SW1) : les deux pings continuent. Remets `no shutdown`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Un VLAN ne passe pas | `show interfaces trunk` sur `Po1` : le VLAN est-il autorisé et actif des deux côtés ? |
| `Po1(SD)` | Aucun port membre n'est actif : `show etherchannel summary`, puis les états des ports. |

**Suite : [lab 03](lab-03-intermediaire-modes-lacp-pagp.md).**
