# Lab 02 — Options DHCP et durée de bail

<div align="center">
  <img src="https://img.shields.io/badge/LAB-02-2563EB?style=for-the-badge" alt="Lab 02">
  <img src="https://img.shields.io/badge/NIVEAU-JUNIOR-059669?style=for-the-badge" alt="Niveau junior">
  <img src="https://img.shields.io/badge/DOMAINE-DHCP-7C3AED?style=for-the-badge" alt="Domaine dhcp">
</div>

**Niveau : Junior**

## Objectif

Faire annoncer par R1 un serveur DNS et un nom de domaine, régler la durée de bail, puis libérer et renouveler un bail depuis le PC.

## Scénario professionnel

Vous êtes technicien réseau chargé de faire évoluer le serveur DHCP de l'agence (`R1`, `192.0.2.1/24`) avant l'arrivée d'un futur annuaire interne. Les postes du VLAN 10 (`PC-1` et `PC-2`) doivent désormais recevoir automatiquement l'adresse DNS (`192.0.2.53`) et le nom de domaine (`lab.test`), avec une durée de bail réduite pour faciliter les changements planifiés.

Votre mission consiste à :

1. Compléter le pool DHCP `BUREAU` sur `R1` avec les options `dns-server`, `domain-name` et une durée de bail initiale d'une heure.
2. Libérer puis renouveler le bail sur `PC-1` et vérifier la réception de toutes les options avec `show ip`.
3. Modifier la durée de bail à 30 minutes sur `R1` et constater qu'un renouvellement est nécessaire pour la prendre en compte.
4. Tester la libération d'un bail côté client et côté serveur (`clear ip dhcp binding`).

## Topologie

Identique au lab 01.

```text
PC-1 ──(e0/1)── SW1 ──(e0/0)── (f0/0) R1
PC-2 ──(e0/2)──┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` (fixe) |
| PC-1, PC-2 | e0 | DHCP |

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
interface Ethernet0/0
 description VERS-R1
 switchport mode access
 switchport access vlan 10
 no shutdown
exit
interface range Ethernet0/1 - 2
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
interface FastEthernet0/0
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

1. Sur PC-1 : `ip dhcp -x` puis `ip dhcp`, puis `show ip`. Tu dois lire le DNS `192.0.2.53`, le domaine `lab.test` et une durée de bail proche de 3600 secondes.
2. Sur R1 : `show running-config | section ip dhcp pool`. Les options apparaissent dans le pool.

### Changer la durée de bail

Sur R1 :

```text
configure terminal
ip dhcp pool BUREAU
 lease 0 0 30
end
```

Sur PC-1 : `ip dhcp -x` puis `ip dhcp` puis `show ip`. La durée tombe à environ 1800 secondes. Un bail déjà distribué garde son ancienne durée : il faut le libérer pour voir le changement.

### Libérer un bail

Sur PC-1 : `ip dhcp -x`. Sur R1 : `show ip dhcp binding`. L'entrée de PC-1 a disparu.
Pour retirer un bail à la main côté serveur : `clear ip dhcp binding 192.0.2.101`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le PC n'affiche ni DNS ni domaine | Le PC a-t-il libéré son ancien bail avant de redemander ? |
| La durée de bail n'a pas changé | Même cause : libère le bail, puis redemande. |

## Remise à zéro

Sur les PC : `ip dhcp -x`. Sur R1 : `clear ip dhcp binding *`.

**Suite : [lab 03](lab-03-intermediaire-dhcp-exclusions-hotes-statiques.md).**
