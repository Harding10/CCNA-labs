# Lab 04 — OSPFv3 : le routage dynamique en IPv6

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

**Niveau : Intermédiaire**

## Objectif

Faire apprendre aux routeurs leurs réseaux IPv6 avec OSPFv3, sans route statique, et comparer avec OSPFv2.

## Scénario professionnel

Vous êtes administrateur réseau et votre infrastructure IPv6 s'étend désormais entre deux routeurs R1 et R2 reliés sur `2001:db8:12::/64`. L'exploitation souhaite abandonner les routes statiques pour automatiser l'échange des préfixes `2001:db8:10:1::/64` et `2001:db8:10:2::/64` avec OSPFv3, y compris sur des routeurs sans adressage IPv4.

Votre mission consiste à :

1. Configurer le processus OSPFv3 1 sur R1 et R2 avec un `router-id` explicite (`1.1.1.1` et `2.2.2.2`).
2. Activer OSPFv3 par interface sur `Loopback1` et `FastEthernet0/0` dans l'aire 0.
3. Vérifier l'adjacence et la table de routage IPv6 pour identifier les prochains sauts `FE80::`.
4. Valider la connectivité de bout en bout entre les deux boucles locales avec `ping` sourcé depuis `Loopback1`.

## Topologie

```text
R1 (Loopback1) ──(f0/0)────(f0/0)── R2 (Loopback1)
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Loopback1 | `2001:db8:10:1::1/64` (LAN A) |
| R1 | f0/0 | `2001:db8:12::1/64` |
| R2 | f0/0 | `2001:db8:12::2/64` |
| R2 | Loopback1 | `2001:db8:10:2::1/64` (LAN B) |

## Prérequis

[Lab 03](lab-03-intermediaire-routage-statique-ipv6.md) et [OSPF, lab 02](../14-OSPF/lab-02-intermediaire-router-id-passive.md).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
ipv6 unicast-routing
ipv6 router ospf 1
 router-id 1.1.1.1
exit
interface Loopback1
 ipv6 address 2001:db8:10:1::1/64
 ipv6 ospf 1 area 0
 ipv6 ospf network point-to-point
exit
interface FastEthernet0/0
 ipv6 address 2001:db8:12::1/64
 ipv6 ospf 1 area 0
 no shutdown
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
ipv6 unicast-routing
ipv6 router ospf 1
 router-id 2.2.2.2
exit
interface Loopback1
 ipv6 address 2001:db8:10:2::1/64
 ipv6 ospf 1 area 0
 ipv6 ospf network point-to-point
exit
interface FastEthernet0/0
 ipv6 address 2001:db8:12::2/64
 ipv6 ospf 1 area 0
 no shutdown
end
write memory
```

Deux différences avec OSPFv2 :

- Pas de commande `network` : on active OSPFv3 **sur chaque interface** avec `ipv6 ospf 1 area 0`.
- Le **router-id** est toujours un nombre de 32 bits au format IPv4 (`1.1.1.1`). Sur un routeur qui n'a aucune adresse IPv4, il faut le fixer à la main, sinon OSPFv3 ne démarre pas.

## Vérification

1. Sur R1 : `show ipv6 ospf neighbor`. Un voisin `2.2.2.2`, état `FULL/DR` ou `FULL/BDR`, via `FastEthernet0/0`.
2. Sur R1 : `show ipv6 route ospf`. Une ligne `O  2001:DB8:10:2::/64 [110/2]`, avec comme prochain saut l'adresse **locale au lien** de R2 (`FE80::...`). OSPFv3 utilise toujours `FE80::` pour ses prochains sauts.
3. Sur R1 : `show ipv6 ospf interface brief`. `f0/0` et `Lo1` en `Area 0`, avec leur coût.
4. Sur R1 : `ping 2001:db8:10:2::1 source Loopback1`. Succès : le retour est connu par OSPFv3.
5. Sur R1 : `show ipv6 protocols`. Le processus OSPFv3 1 et son router-id.

## Comparaison OSPFv2 et OSPFv3

| | OSPFv2 | OSPFv3 |
|---|---|---|
| Protocole routé | IPv4 | IPv6 |
| Activation | `network ... area` dans le processus | `ipv6 ospf <id> area <zone>` sur chaque interface |
| Router-id | Pris d'une adresse IPv4 si absent | **À définir** si aucune adresse IPv4 |
| Prochain saut | Adresse IPv4 du voisin | Adresse locale au lien du voisin |
| Voisinage, DR/BDR, coût | Identiques | Identiques |

## À retenir

Le fonctionnement d'OSPF ne change pas : voisins, zones, DR/BDR, coût. Seuls changent l'activation (par interface) et les adresses utilisées.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Aucun voisin | `show ipv6 ospf interface brief` : l'interface est-elle dans le processus ? Les deux côtés ont-ils `ipv6 unicast-routing` ? |
| `OSPFv3 ... no router-id` | Définis `router-id` dans `ipv6 router ospf`. |
| La route manque | La loopback a-t-elle `ipv6 ospf 1 area 0` et `ipv6 ospf network point-to-point` ? |

**Suite : [lab 05](lab-05-intermediaire-dhcpv6.md).**
