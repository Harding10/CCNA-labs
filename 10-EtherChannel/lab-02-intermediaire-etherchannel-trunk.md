# Lab 02 — EtherChannel en trunk avec deux VLAN

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ETHERCHANNEL-7C3AED?style=for-the-badge" alt="Domaine etherchannel">
</div>

**Niveau : Intermédiaire**

## Objectif

Transporter les VLAN 10 et 20 sur un seul lien logique composé de deux câbles, et vérifier que les deux VLAN traversent le canal.

## Topologie

```text
PC-A (V10) ─(Gi0/2)┐       ┌───(Gi0/0)────(Gi0/0)───┐       ┌(Gi0/2)─ PC-B (V10)
                   SW1 ────┤                         ├──── SW2
PC-C (V20) ─(Gi0/3)┘       └───(Gi0/1)────(Gi0/1)───┘       └(Gi0/3)─ PC-D (V20)
```

| Équipement | Adresse | VLAN |
|---|---|---|
| PC-A | `192.0.2.10/24` | 10 |
| PC-B | `192.0.2.11/24` | 10 |
| PC-C | `198.51.100.10/24` | 20 |
| PC-D | `198.51.100.11/24` | 20 |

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
interface range GigabitEthernet0/0 - 1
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
interface GigabitEthernet0/2
 description PC-A
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface GigabitEthernet0/3
 description PC-C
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
interface range GigabitEthernet0/0 - 1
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
interface GigabitEthernet0/2
 description PC-B
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface GigabitEthernet0/3
 description PC-D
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
PC-A> ip 192.0.2.10/24
PC-B> ip 192.0.2.11/24
PC-C> ip 198.51.100.10/24
PC-D> ip 198.51.100.11/24
```

## Vérification

1. `show etherchannel summary` sur SW1 : `Po1(SU)` avec `Gi0/0(P)` et `Gi0/1(P)`, protocole `LACP`.
2. `show interfaces trunk` sur SW1 : `Po1`, VLAN `10,20` autorisés et actifs.
3. `PC-A> ping 192.0.2.11 -c 2` et `PC-C> ping 198.51.100.11 -c 2` : succès.
4. Sur SW1 : `show etherchannel 1 port-channel` : état du canal, ports membres, et mode de répartition.
5. Sur SW1 : `show etherchannel load-balance` : la méthode de répartition du trafic entre les câbles (par défaut : adresses source et destination).
6. Coupe un câble (`shutdown` sur `Gi0/1` de SW1) : les deux pings continuent. Remets `no shutdown`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Un VLAN ne passe pas | `show interfaces trunk` sur `Po1` : le VLAN est-il autorisé et actif des deux côtés ? |
| `Po1(SD)` | Aucun port membre n'est actif : `show etherchannel summary`, puis les états des ports. |

**Suite : [lab 03](lab-03-intermediaire-modes-lacp-pagp.md).**
