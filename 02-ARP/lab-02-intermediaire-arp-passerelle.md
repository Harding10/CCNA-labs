# Lab 02 — ARP et passerelle : deux réseaux

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ARP-7C3AED?style=for-the-badge" alt="Domaine arp">
</div>

**Niveau : Intermédiaire**

## Objectif

Comprendre qu'un PC ne demande en ARP que l'adresse MAC de sa **passerelle** quand il parle à un autre réseau, et que la destination finale n'apparaît jamais dans sa table ARP.

## Topologie

```text
PC-A ──(Gi0/1)── SW-A ──(Gi0/0)── (Gi0/0) R1 (Gi0/1) ──(Gi0/0)── SW-B ──(Gi0/1)── PC-B
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `192.0.2.1/24` |
| R1 | Gi0/1 | `198.51.100.1/24` |
| PC-A | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-B | e0 | `198.51.100.10/24`, passerelle `198.51.100.1` |

## Prérequis

[Lab 01](lab-01-junior-observer-arp.md) et [Ping-ICMP, lab 03](../01-Ping-ICMP/lab-03-junior-ping-passerelle.md).

## Configuration

### SW-A et SW-B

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

Même configuration sur SW-B, en remplaçant le nom par `SW-B`.

### R1

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet0/1
 ip address 198.51.100.1 255.255.255.0
 no shutdown
end
write memory
```

### PC-A et PC-B

```text
PC-A> ip 192.0.2.10/24 192.0.2.1
PC-B> ip 198.51.100.10/24 198.51.100.1
```

## Vérification

1. `PC-A> clear arp`, puis `ping 198.51.100.10 -c 2`, puis `arp`.
   La table de PC-A contient **`192.0.2.1`** (la passerelle) et **pas** `198.51.100.10`.
2. Sur R1 : `show interfaces GigabitEthernet0/0 | include address`. Note l'adresse MAC de R1 sur ce port (`address is ...`).
3. Compare avec l'entrée `192.0.2.1` de la table ARP de PC-A : c'est la **même MAC**.
4. Sur R1 : `show ip arp`. Il contient `192.0.2.10` (PC-A) **et** `198.51.100.10` (PC-B), chacun côté de son interface.
5. Sur PC-B : `arp`. Elle ne contient que `198.51.100.1`.

## À retenir

Dans le paquet de PC-A vers PC-B :

| Champ | Valeur |
|---|---|
| IP destination | `198.51.100.10` (PC-B) |
| MAC destination | MAC de R1 côté `192.0.2.1` (la passerelle) |

L'adresse IP vise la destination finale. L'adresse MAC vise le prochain saut.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `arp` ne contient pas la passerelle | `show ip` sur le PC : une passerelle est-elle définie ? |
| Le ping échoue | `show ip interface brief` sur R1, puis `ping` vers la passerelle seule. |

**Suite : [lab 03](lab-03-avance-depannage-arp.md).**
