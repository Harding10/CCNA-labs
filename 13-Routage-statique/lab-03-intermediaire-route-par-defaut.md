# Lab 03 — Route par défaut et route vers Null0

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STATIC-ROUTING-7C3AED?style=for-the-badge" alt="Domaine static-routing">
</div>

**Niveau : Intermédiaire**

## Objectif

Configurer un routeur d'extrémité (stub) avec une seule route par défaut, puis bloquer une adresse précise avec une route hôte vers `Null0`.

## Topologie

```text
PC-A ──(Gi0/1)── SW-A ──(Gi0/0)── (Gi0/0) R1 (Gi0/1) ──────── (Gi0/0) R2 ── Loopback0, Loopback1
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `192.0.2.1/24` (LAN A) |
| R1 | Gi0/1 | `10.0.12.1/30` |
| R2 | Gi0/0 | `10.0.12.2/30` |
| R2 | Loopback0 | `203.0.113.1/24` (« Internet » 1) |
| R2 | Loopback1 | `198.51.100.1/24` (« Internet » 2) |
| PC-A | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |

## Prérequis

[Lab 02](lab-02-junior-routes-statiques-3-routeurs.md).

## Configuration

### SW-A

```text
enable
configure terminal
hostname SW-A
interface range GigabitEthernet0/0 - 1
 switchport mode access
 no shutdown
exit
interface GigabitEthernet0/1
 spanning-tree portfast
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 description LAN-A
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet0/1
 description VERS-R2
 ip address 10.0.12.1 255.255.255.252
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 10.0.12.2
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
interface GigabitEthernet0/0
 description VERS-R1
 ip address 10.0.12.2 255.255.255.252
 no shutdown
exit
interface Loopback0
 ip address 203.0.113.1 255.255.255.0
exit
interface Loopback1
 ip address 198.51.100.1 255.255.255.0
exit
ip route 192.0.2.0 255.255.255.0 10.0.12.1
end
write memory
```

### PC-A

```text
PC-A> ip 192.0.2.10/24 192.0.2.1
```

## Vérification

1. Sur R1 : `show ip route`. En tête : `Gateway of last resort is 10.0.12.2 to network 0.0.0.0`. Une seule route statique : `S*   0.0.0.0/0 [1/0] via 10.0.12.2`.
2. `PC-A> ping 203.0.113.1 -c 2` et `PC-A> ping 198.51.100.1 -c 2` : succès avec **une seule** route côté R1.
3. `PC-A> trace 203.0.113.1` : `192.0.2.1`, `10.0.12.2`, puis `203.0.113.1`.

### Bloquer une adresse avec une route hôte

Sur R1 :

```text
configure terminal
ip route 203.0.113.77 255.255.255.255 Null0
end
```

1. `show ip route 203.0.113.77` : la route `/32` vers `Null0`.
2. `PC-A> ping 203.0.113.77 -c 2` : échec rapide, R1 jette le paquet et renvoie un message « destination inaccessible » à PC-A.
3. `PC-A> ping 203.0.113.1 -c 2` : toujours un succès.

La route `/32` est plus précise que la route par défaut : elle gagne pour cette adresse seulement.

## À retenir

- Une route par défaut (`0.0.0.0/0`) sert de « tout le reste » : idéale pour un site relié à un seul voisin.
- `Null0` est une destination qui jette les paquets : utile pour bloquer un réseau ou une adresse sans ACL.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Pas de `Gateway of last resort` | La route par défaut est-elle installée ? Le prochain saut `10.0.12.2` est-il joignable ? |
| Les pings partent mais ne reviennent pas | R2 a-t-il la route de retour vers `192.0.2.0/24` ? |

**Suite : [lab 04](lab-04-intermediaire-route-flottante.md).**
