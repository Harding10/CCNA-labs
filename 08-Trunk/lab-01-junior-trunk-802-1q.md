# Lab 01 — Trunk 802.1Q entre deux switches

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-TRUNKING-7C3AED?style=for-the-badge" alt="Domaine trunking">
</div>

**Niveau : Junior**

## Objectif

Relier deux switches par un trunk pour que les VLAN 10 et 20 existent des deux côtés, et vérifier que chaque VLAN traverse le câble.

## Topologie

```text
PC-A (VLAN 10) ─(Gi0/2)┐                       ┌(Gi0/2)─ PC-B (VLAN 10)
                       SW1 ──(Gi0/0)──(Gi0/0)── SW2
PC-C (VLAN 20) ─(Gi0/3)┘                       └(Gi0/3)─ PC-D (VLAN 20)
```

| Équipement | Adresse | VLAN |
|---|---|---|
| PC-A | `192.0.2.10/24` | 10 |
| PC-B | `192.0.2.11/24` | 10 |
| PC-C | `198.51.100.10/24` | 20 |
| PC-D | `198.51.100.11/24` | 20 |

## Prérequis

[VLAN, lab 01](../07-VLAN/lab-01-junior-creer-vlan.md).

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
interface GigabitEthernet0/0
 description TRUNK-VERS-SW2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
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
interface GigabitEthernet0/0
 description TRUNK-VERS-SW1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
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

1. Sur SW1 : `show interfaces trunk`. `Gi0/0` est en mode `on`, encapsulation `802.1q`, statut `trunking`, VLAN natif `1`. Les VLAN autorisés et actifs sont `10,20`.
2. Sur SW1 : `show interfaces GigabitEthernet0/0 switchport`. Cherche `Operational Mode: trunk`.
3. `PC-A> ping 192.0.2.11 -c 2` : succès, le VLAN 10 traverse le trunk.
4. `PC-C> ping 198.51.100.11 -c 2` : succès, le VLAN 20 aussi.
5. `PC-A> ping 198.51.100.11 -c 2` : échec. Il n'y a pas de routage entre les VLAN.
6. Sur SW2 : `show mac address-table dynamic`. Les MAC de PC-A et PC-C apparaissent sur `Gi0/0` : elles sont apprises à travers le trunk.

## À retenir

Sur un trunk 802.1Q, chaque trame est étiquetée avec son numéro de VLAN, sauf celles du VLAN natif. Les deux extrémités doivent être configurées en trunk.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Un VLAN ne passe pas | `show interfaces trunk` : le VLAN est-il dans la liste « allowed » et « active » ? Existe-t-il sur **les deux** switches ? |
| `show interfaces trunk` est vide | Le mode du port : un seul côté en trunk ne suffit pas. |

**Suite : [lab 02](lab-02-intermediaire-vlan-autorises-natif.md).**
