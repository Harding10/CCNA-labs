# Lab 03 — Port routé et sortie du réseau

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-INTER-VLAN-7C3AED?style=for-the-badge" alt="Domaine inter-vlan">
</div>

**Niveau : Intermédiaire**

## Objectif

Relier le switch de couche 3 à un routeur par un **port routé** (`no switchport`), pour que les deux VLAN accèdent à un réseau extérieur grâce à une route par défaut.

## Topologie

```text
PC-A (VLAN 10) ──(Gi0/1)┐
                        SW1 ──(Gi0/0)──── (Gi0/0) R1 ── Loopback0 (réseau extérieur)
PC-C (VLAN 20) ──(Gi0/2)┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| SW1 | Vlan10 | `192.0.2.1/24` |
| SW1 | Vlan20 | `198.51.100.1/24` |
| SW1 | Gi0/0 (port routé) | `10.0.0.2/30` |
| R1 | Gi0/0 | `10.0.0.1/30` |
| R1 | Loopback0 | `203.0.113.1/24` (représente Internet) |
| PC-A | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-C | e0 | `198.51.100.10/24`, passerelle `198.51.100.1` |

## Prérequis

[Lab 02](lab-02-intermediaire-switch-couche-3-svi.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
ip routing
vlan 10
 name BUREAU
vlan 20
 name INVITES
exit
interface Vlan10
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
interface Vlan20
 ip address 198.51.100.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet0/0
 description LIEN-ROUTE-VERS-R1
 no switchport
 ip address 10.0.0.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet0/1
 description PC-A
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface GigabitEthernet0/2
 description PC-C
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 10.0.0.1
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 description VERS-SW1
 ip address 10.0.0.1 255.255.255.252
 no shutdown
exit
interface Loopback0
 description INTERNET-SIMULE
 ip address 203.0.113.1 255.255.255.0
exit
ip route 192.0.2.0 255.255.255.0 10.0.0.2
ip route 198.51.100.0 255.255.255.0 10.0.0.2
end
write memory
```

### PC

```text
PC-A> ip 192.0.2.10/24 192.0.2.1
PC-C> ip 198.51.100.10/24 198.51.100.1
```

## Vérification

1. Sur SW1 : `show interfaces GigabitEthernet0/0 switchport`. La première ligne indique `Switchport: Disabled` : le port n'est plus un port de commutation, c'est un port routé.
2. Sur SW1 : `ping 10.0.0.1` répond.
3. Sur SW1 : `show ip route`. Les deux réseaux de VLAN, le réseau `10.0.0.0/30`, et une route par défaut `S*` vers `10.0.0.1`.
4. `PC-A> ping 203.0.113.1 -c 2` : succès. Le paquet traverse SW1, puis R1.
5. `PC-C> trace 203.0.113.1` : `198.51.100.1`, `10.0.0.1`, puis `203.0.113.1`.
6. `PC-A> ping 198.51.100.10 -c 2` : toujours un succès, routé par SW1 seul.

## À retenir

Aller vers l'extérieur demande **deux** routes : la route par défaut sur SW1 (pour l'aller) et les routes vers les VLAN sur R1 (pour le retour). Sans les routes de R1, le ping de PC-A atteint `203.0.113.1`, mais R1 ne sait pas répondre.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `ping 10.0.0.1` échoue depuis SW1 | `no switchport` est-il appliqué ? `show ip interface brief` sur les deux équipements. |
| Les PC joignent leur passerelle mais pas `203.0.113.1` | La route par défaut de SW1 (`show ip route`), puis les routes de retour sur R1. |

**Suite : [lab 04](lab-04-avance-depannage-inter-vlan.md).**
