# Lab 02 — Options DHCP et durée de bail

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-DHCP-7C3AED?style=for-the-badge" alt="Domaine dhcp">
</div>

**Niveau : Junior**

## Objectif

Faire annoncer par R1 un serveur DNS et un nom de domaine, régler la durée de bail, puis libérer et renouveler un bail depuis le PC.

## Topologie

Identique au lab 01.

```text
PC-A ──(Gi0/1)── SW1 ──(Gi0/0)── (Gi0/0) R1
PC-B ──(Gi0/2)──┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `192.0.2.1/24` (fixe) |
| PC-A, PC-B | e0 | DHCP |

Le serveur DNS annoncé, `192.0.2.53`, n'existe pas dans ce lab : on vérifie seulement que le client reçoit l'option. Le DNS sera construit dans un autre dossier.

## Prérequis

[Lab 01](lab-01-junior-dhcp-simple.md). La configuration est rappelée en entier ci-dessous.

## Configuration

### SW1 (inchangé depuis le lab 01)

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
exit
interface GigabitEthernet0/0
 description VERS-R1
 switchport mode access
 switchport access vlan 10
 no shutdown
exit
interface range GigabitEthernet0/1 - 2
 description PC
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
end
write memory
```

### R1 (options ajoutées)

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 description LAN-BUREAU
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp excluded-address 192.0.2.150 192.0.2.254
ip dhcp pool BUREAU
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
 dns-server 192.0.2.53
 domain-name lab.test
 lease 0 1
end
write memory
```

## Vérification

1. Sur PC-A : `ip dhcp -x` puis `ip dhcp`, puis `show ip`. Tu dois lire le DNS `192.0.2.53`, le domaine `lab.test` et une durée de bail proche de 3600 secondes.
2. Sur R1 : `show running-config | section ip dhcp pool`. Les options apparaissent dans le pool.

### Changer la durée de bail

Sur R1 :

```text
configure terminal
ip dhcp pool BUREAU
 lease 0 0 30
end
```

Sur PC-A : `ip dhcp -x` puis `ip dhcp` puis `show ip`. La durée tombe à environ 1800 secondes. Un bail déjà distribué garde son ancienne durée : il faut le libérer pour voir le changement.

### Libérer un bail

Sur PC-A : `ip dhcp -x`. Sur R1 : `show ip dhcp binding`. L'entrée de PC-A a disparu.
Pour retirer un bail à la main côté serveur : `clear ip dhcp binding 192.0.2.101`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le PC n'affiche ni DNS ni domaine | Le PC a-t-il libéré son ancien bail avant de redemander ? |
| La durée de bail n'a pas changé | Même cause : libère le bail, puis redemande. |

## Remise à zéro

Sur les PC : `ip dhcp -x`. Sur R1 : `clear ip dhcp binding *`.

**Suite : [lab 03](lab-03-intermediaire-dhcp-exclusions-hotes-statiques.md).**
