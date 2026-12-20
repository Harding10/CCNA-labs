# Lab 01 — Observer ARP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ARP-7C3AED?style=for-the-badge" alt="Domaine arp">
</div>

**Niveau : Junior**

## Objectif

Lire les tables ARP d'un PC et d'un routeur, provoquer une entrée `Incomplete`, et relier ARP à la table MAC du switch.

## Topologie

```text
PC-A ──(Gi0/1)── SW1 ──(Gi0/0)── (Gi0/0) R1
PC-B ──(Gi0/2)──┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `192.0.2.1/24` |
| PC-A | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-B | e0 | `192.0.2.11/24`, passerelle `192.0.2.1` |

## Prérequis

[Ping-ICMP, lab 01](../01-Ping-ICMP/lab-01-junior-premier-ping.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface GigabitEthernet0/0
 description VERS-R1
 switchport mode access
 no shutdown
exit
interface range GigabitEthernet0/1 - 2
 description PC
 switchport mode access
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
interface GigabitEthernet0/0
 description LAN
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
write memory
```

### PC-A et PC-B

```text
PC-A> ip 192.0.2.10/24 192.0.2.1
PC-B> ip 192.0.2.11/24 192.0.2.1
```

## Vérification

1. `PC-A> clear arp`, puis `arp` : la table est vide.
2. `PC-A> ping 192.0.2.11 -c 2`, puis `arp` : une entrée `192.0.2.11` avec la MAC de PC-B.
3. Sur R1 : `show ip arp`. Tu vois `192.0.2.1` (l'interface de R1, âge `-`) et, après un ping de R1 vers `192.0.2.10`, l'entrée de PC-A avec son âge en minutes.
4. Sur R1 : `ping 192.0.2.99` (personne n'a cette adresse), puis `show ip arp`. L'entrée `192.0.2.99` est `Incomplete` : R1 a demandé « qui a cette adresse ? » et personne n'a répondu.
5. Sur SW1 : `show mac address-table dynamic`. Deux ou trois MAC : celles de PC-A, PC-B et R1, chacune avec son port. L'adresse de `192.0.2.99` n'y est pas.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `arp` vide après le ping | Le ping a-t-il réussi ? Sans réponse, pas d'entrée. |
| `show ip arp` ne montre pas PC-A | Fais d'abord `ping 192.0.2.10` depuis R1. |

**Suite : [lab 02](lab-02-intermediaire-arp-passerelle.md).**
