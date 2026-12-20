# Lab 01 — Créer des VLAN et affecter les ports

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-VLAN-7C3AED?style=for-the-badge" alt="Domaine vlan">
</div>

**Niveau : Junior**

## Objectif

Créer deux VLAN sur un switch, y affecter des ports en access, et vérifier que deux PC du même réseau IP ne peuvent plus se joindre s'ils sont dans des VLAN différents.

## Topologie

```text
PC-A (VLAN 10) ──(Gi0/1)┐
PC-B (VLAN 10) ──(Gi0/2)┤ SW1
PC-C (VLAN 20) ──(Gi0/3)┤
PC-D (VLAN 20) ──(Gi0/4)┘
```

| Équipement | Adresse | VLAN |
|---|---|---|
| PC-A | `192.0.2.10/24` | 10 BUREAU |
| PC-B | `192.0.2.11/24` | 10 BUREAU |
| PC-C | `192.0.2.12/24` | 20 INVITES |
| PC-D | `192.0.2.13/24` | 20 INVITES |

Les quatre PC ont volontairement la **même** plage d'adresses : seul le VLAN les sépare.

## Prérequis

[Switch de base, lab 02](../03-Switch-de-base/lab-02-junior-table-mac.md).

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
interface range GigabitEthernet0/1 - 2
 description BUREAU
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface range GigabitEthernet0/3 - 4
 description INVITES
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
end
write memory
```

### PC

```text
PC-A> ip 192.0.2.10/24
PC-B> ip 192.0.2.11/24
PC-C> ip 192.0.2.12/24
PC-D> ip 192.0.2.13/24
```

## Vérification

1. Sur SW1 : `show vlan brief`. Les VLAN 10 et 20 existent, avec `Gi0/1-2` dans le premier et `Gi0/3-4` dans le second. Le VLAN 1 contient les autres ports.
2. `PC-A> ping 192.0.2.11 -c 2` : **succès**, même VLAN.
3. `PC-C> ping 192.0.2.13 -c 2` : **succès**, même VLAN.
4. `PC-A> ping 192.0.2.12 -c 2` : **échec**. PC-C a une adresse du même réseau, mais le switch ne laisse pas la demande ARP de PC-A traverser vers le VLAN 20.
5. Sur SW1 : `show mac address-table vlan 20`. Seules les MAC de PC-C et PC-D apparaissent.
6. Sur SW1 : `show interfaces GigabitEthernet0/1 switchport`. Lis `Administrative Mode: static access` et `Access Mode VLAN: 10 (BUREAU)`.

## À retenir

Un VLAN, c'est un domaine de diffusion séparé : une trame de diffusion (comme ARP) reste dans son VLAN. Pour faire communiquer deux VLAN, il faut un routeur (dossier Inter-VLAN).

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Un port apparaît dans le mauvais VLAN | `show vlan brief`, puis `show running-config interface GigabitEthernet0/x`. |
| Le ping entre PC du même VLAN échoue | Adresses des PC (`show ip`) et état du port (`show interfaces status`). |

**Suite : [lab 02](lab-02-intermediaire-vlan-voix.md).**
