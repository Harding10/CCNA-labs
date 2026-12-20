# Lab 01 — SNMPv2c : interroger un routeur

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SNMP-7C3AED?style=for-the-badge" alt="Domaine snmp">
</div>

**Niveau : Junior**

## Objectif

Configurer R1 comme agent SNMP en lecture seule, et l'interroger depuis ta machine pour lire son nom, sa durée de fonctionnement et la liste de ses interfaces.

## Topologie

```text
R1 (Gi0/0) ──── Nœud NAT de GNS3 ──── ta machine
```

## Prérequis

[Ping-ICMP, lab 03](../01-Ping-ICMP/lab-03-junior-ping-passerelle.md). Les outils `snmp` installés sur ta machine (voir le [README](README.md)).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 ip address dhcp
 no shutdown
exit
snmp-server community Lab-Lecture-2026 RO
snmp-server location Laboratoire-GNS3
snmp-server contact admin@lab.test
end
write memory
```

Relève l'adresse reçue : `show ip interface brief` (par exemple `192.168.122.x`), notée `<IP-R1>` ci-dessous.

`RO` signifie lecture seule : la communauté ne permet que de consulter. Une communauté en lecture-écriture (`RW`) permettrait de modifier l'équipement : à éviter.

## Vérification

Sur ta machine :

1. `ping <IP-R1>` : R1 répond.
2. Nom de l'équipement (`sysName`) :

```text
snmpget -v2c -c Lab-Lecture-2026 <IP-R1> 1.3.6.1.2.1.1.5.0
```

   Résultat : `SNMPv2-MIB::sysName.0 = STRING: R1`.

3. Durée de fonctionnement (`sysUpTime`) : `snmpget -v2c -c Lab-Lecture-2026 <IP-R1> 1.3.6.1.2.1.1.3.0`.
4. Emplacement : `snmpget -v2c -c Lab-Lecture-2026 <IP-R1> 1.3.6.1.2.1.1.6.0` : `Laboratoire-GNS3`.
5. Liste des interfaces (`ifDescr`) :

```text
snmpwalk -v2c -c Lab-Lecture-2026 <IP-R1> 1.3.6.1.2.1.2.2.1.2
```

   Tu lis `GigabitEthernet0/0`, `GigabitEthernet0/1`, `Loopback`… une ligne par interface.

6. Avec une mauvaise communauté : `snmpget -v2c -c mauvaise <IP-R1> 1.3.6.1.2.1.1.5.0` : `Timeout: No Response`.
7. Sur R1 : `show snmp`. Les compteurs de requêtes reçues (`SNMP packets input`) ont augmenté.
8. Sur R1 : `show snmp community`. Le nom de la communauté et son état.

## Les OID à connaître

| OID | Nom | Contenu |
|---|---|---|
| `1.3.6.1.2.1.1.5.0` | `sysName` | Nom de l'équipement |
| `1.3.6.1.2.1.1.3.0` | `sysUpTime` | Durée depuis le dernier démarrage |
| `1.3.6.1.2.1.2.2.1.2` | `ifDescr` | Nom des interfaces |
| `1.3.6.1.2.1.2.2.1.8` | `ifOperStatus` | État de chaque interface (1 = up, 2 = down) |

## À retenir

SNMPv2c envoie la communauté **en clair** : n'importe qui qui capture le trafic la lit. C'est acceptable en laboratoire, jamais en production. Le lab suivant corrige cela avec SNMPv3.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `Timeout: No Response` | Adresse de R1 (`show ip interface brief`), `ping`, communauté exacte (majuscules comprises). |
| Pas d'adresse DHCP sur R1 | `Gi0/0` est-elle bien reliée au nœud NAT ? Le nœud NAT est-il démarré ? |
| `snmpget` introuvable | `sudo apt install snmp`. |

**Suite : [lab 02](lab-02-intermediaire-snmpv3.md).**
