# Lab 01 — Adresser des interfaces en IPv6

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

**Niveau : Junior**

## Objectif

Donner une adresse IPv6 à un routeur et à deux PC, lire l'adresse globale et l'adresse locale au lien, et voir les voisins découverts.

## Topologie

```text
PC-A ──(Gi0/1)── SW1 ──(Gi0/0)── (Gi0/0) R1
PC-B ──(Gi0/2)──┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `2001:db8:10:1::1/64` |
| PC-A | e0 | `2001:db8:10:1::10/64` |
| PC-B | e0 | `2001:db8:10:1::11/64` |

## Prérequis

[IPv4, lab 02](../04-IPv4-Subnetting/lab-02-junior-decouper-en-26.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range GigabitEthernet0/0 - 2
 switchport mode access
 no shutdown
exit
interface range GigabitEthernet0/1 - 2
 spanning-tree portfast
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
ipv6 unicast-routing
interface GigabitEthernet0/0
 description LAN
 ipv6 address 2001:db8:10:1::1/64
 no shutdown
end
write memory
```

### PC

```text
PC-A> ip 2001:db8:10:1::10/64
PC-B> ip 2001:db8:10:1::11/64
```

## Vérification

1. Sur R1 : `show ipv6 interface brief`. `Gi0/0` affiche **deux** adresses : `FE80::...` (locale au lien, créée automatiquement) et `2001:DB8:10:1::1` (globale).
2. Sur R1 : `show ipv6 interface GigabitEthernet0/0`. Tu lis aussi les groupes de multidiffusion rejoints : `FF02::1` (tous les nœuds), `FF02::2` (tous les routeurs) et `FF02::1:FFxx:xxxx` (nœud sollicité).
3. Sur PC-A : `show ipv6`. L'adresse globale et l'adresse locale au lien du PC.
4. `PC-A> ping 2001:db8:10:1::1 -c 3` : succès. `PC-A> ping 2001:db8:10:1::11 -c 3` : succès.
5. Sur R1 : `show ipv6 neighbors`. Les voisins découverts, avec leur adresse MAC et l'état `REACH` : c'est l'équivalent IPv6 de la table ARP, géré par **NDP** (Neighbor Discovery).
6. `PC-A> ping fe80::...` n'est pas pratique : une adresse locale au lien exige de préciser l'interface. Sur R1, `ping FE80::<PC-A> GigabitEthernet0/0` l'accepte.

## Les types d'adresses

| Type | Début | Rôle |
|---|---|---|
| Globale (unicast) | `2000::/3` (ici `2001:db8:`) | Joignable sur le réseau, équivalent d'une adresse publique |
| Locale au lien | `FE80::/10` | Voisins directs seulement, jamais routée |
| Multidiffusion | `FF00::/8` | Un groupe : `FF02::1` tous les nœuds, `FF02::2` tous les routeurs |

## À retenir

- Une interface IPv6 a toujours **au moins** une adresse locale au lien, et peut avoir plusieurs adresses.
- Le préfixe d'un réseau local fait presque toujours `/64`.
- Les zéros se compressent : `2001:db8:10:1::1` remplace `2001:0db8:0010:0001:0000:0000:0000:0001`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le PC n'accepte pas l'adresse | Syntaxe `ip 2001:db8:10:1::10/64`. Sur une ancienne version du VPCS, passe en mode `ip auto` (lab suivant). |
| Le ping échoue | `show ipv6 neighbors` sur R1 : le PC y figure-t-il ? Les deux sont-ils dans le même `/64` ? |

**Suite : [lab 02](lab-02-junior-eui64-slaac.md).**
