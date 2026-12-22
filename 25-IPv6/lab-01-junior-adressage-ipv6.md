# Lab 01 — Adresser des interfaces en IPv6

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

**Niveau : Junior**

## Objectif

Donner une adresse IPv6 à un routeur et à deux PC, lire l'adresse globale et l'adresse locale au lien, et voir les voisins découverts.

## Scénario professionnel

Vous êtes technicien réseau junior dans une organisation qui lance un pilote IPv6 sur un segment local isolé. Avant de généraliser le protocole, votre responsable vous demande de valider l'adressage manuel du routeur R1 et des postes PC-1 et PC-2 dans le préfixe `2001:db8:10:1::/64`.

Votre mission consiste à :

1. Préparer SW1 et activer le routage IPv6 sur le routeur R1.
2. Attribuer les adresses globales IPv6 à R1, PC-1 et PC-2 dans le sous-réseau `2001:db8:10:1::/64`.
3. Identifier les adresses locales au lien (`FE80::`) et les groupes de multidiffusion rejoints par R1.
4. Tester la connectivité IPv6 et inspecter la table de voisinage NDP avec `show ipv6 neighbors`.

## Topologie

```text
PC-1 ──(e0/1)── SW1 ──(e0/0)── (f0/0) R1
PC-2 ──(e0/2)──┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `2001:db8:10:1::1/64` |
| PC-1 | e0 | `2001:db8:10:1::10/64` |
| PC-2 | e0 | `2001:db8:10:1::11/64` |

## Prérequis

[IPv4, lab 02](../04-IPv4-Subnetting/lab-02-junior-decouper-en-26.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range Ethernet0/0 - 2
 switchport mode access
 no shutdown
exit
interface range Ethernet0/1 - 2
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
interface FastEthernet0/0
 description LAN
 ipv6 address 2001:db8:10:1::1/64
 no shutdown
end
write memory
```

### PC

```text
PC-1> ip 2001:db8:10:1::10/64
PC-2> ip 2001:db8:10:1::11/64
```

## Vérification

1. Sur R1 : `show ipv6 interface brief`. `f0/0` affiche **deux** adresses : `FE80::...` (locale au lien, créée automatiquement) et `2001:DB8:10:1::1` (globale).
2. Sur R1 : `show ipv6 interface FastEthernet0/0`. Tu lis aussi les groupes de multidiffusion rejoints : `FF02::1` (tous les nœuds), `FF02::2` (tous les routeurs) et `FF02::1:FFxx:xxxx` (nœud sollicité).
3. Sur PC-1 : `show ipv6`. L'adresse globale et l'adresse locale au lien du PC.
4. `PC-1> ping 2001:db8:10:1::1 -c 3` : succès. `PC-1> ping 2001:db8:10:1::11 -c 3` : succès.
5. Sur R1 : `show ipv6 neighbors`. Les voisins découverts, avec leur adresse MAC et l'état `REACH` : c'est l'équivalent IPv6 de la table ARP, géré par **NDP** (Neighbor Discovery).
6. `PC-1> ping fe80::...` n'est pas pratique : une adresse locale au lien exige de préciser l'interface. Sur R1, `ping FE80::<PC-1> FastEthernet0/0` l'accepte.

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
