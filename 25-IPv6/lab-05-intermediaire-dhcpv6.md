# Lab 05 — DHCPv6 sans état et avec état

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

**Niveau : Intermédiaire**

## Objectif

Distribuer des paramètres IPv6 de deux façons : **sans état** (le client fabrique son adresse par SLAAC et demande seulement le DNS à DHCPv6), puis **avec état** (le serveur attribue l'adresse elle-même, comme DHCP en IPv4).

## Scénario professionnel

Vous êtes administrateur réseau dans un service qui déploie IPv6 sur le segment `2001:db8:10:1::/64`. Vos équipes ont besoin d'évaluer deux stratégies de distribution automatique vers les postes clients (représentés par R2) : conserver SLAAC avec un serveur DNS fourni par DHCPv6, ou centraliser complètement l'attribution des adresses et le suivi des baux.

Votre mission consiste à :

1. Déployer DHCPv6 sans état sur R1 (`other-config-flag`) pour diffuser le DNS `2001:db8:10:1::53` et le domaine `lab.test`.
2. Vérifier sur R2 l'adresse SLAAC obtenue et la réception des options réseau.
3. Basculer R1 vers DHCPv6 avec état (`managed-config-flag` et `no-autoconfig`) avec le pool `ETAT`.
4. Contrôler les baux attribués côté serveur avec `show ipv6 dhcp binding` et comparer les trois modes.

## Topologie

R1 est le routeur et le serveur DHCPv6. R2 joue un simple poste du LAN, car le VPCS ne sait pas faire de DHCPv6.

```text
R1 ──(f0/0)── SW1 ──(e0/1)── R2 (poste)
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `2001:db8:10:1::1/64` |
| R2 (poste) | f0/0 | Obtenue automatiquement |

## Prérequis

[Lab 02](lab-02-junior-eui64-slaac.md) et [DHCP IPv4](../05-DHCP/README.md). Ce lab dépend du comportement de l'image IOSv utilisée : si une commande est refusée, note-le.

## Configuration commune

### SW1

```text
enable
configure terminal
hostname SW1
interface range Ethernet0/0 - 1
 switchport mode access
 no shutdown
end
write memory
```

### R2 (poste, sans routage IPv6)

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 no shutdown
end
```

`ipv6 unicast-routing` n'est volontairement **pas** activé sur R2 : il se comporte comme un hôte.

## Partie A — DHCPv6 sans état

### R1

```text
enable
configure terminal
hostname R1
ipv6 unicast-routing
ipv6 dhcp pool OPTIONS
 dns-server 2001:db8:10:1::53
 domain-name lab.test
exit
interface FastEthernet0/0
 ipv6 address 2001:db8:10:1::1/64
 ipv6 nd other-config-flag
 ipv6 dhcp server OPTIONS
 no shutdown
end
write memory
```

`ipv6 nd other-config-flag` ajoute, dans les annonces du routeur, le message « pour les autres paramètres (DNS…), demandez à DHCPv6 ».

### R2

```text
configure terminal
interface FastEthernet0/0
 ipv6 address autoconfig
end
```

### Vérification

1. Sur R2 : `show ipv6 interface brief`. Une adresse `2001:DB8:10:1:...` : fabriquée par **SLAAC**, pas par un serveur.
2. Sur R2 : `show ipv6 dhcp interface` (selon l'image) ou `show ipv6 interface FastEthernet0/0`. R2 a reçu `DNS server 2001:DB8:10:1::53` et le nom de domaine `lab.test` par DHCPv6.
3. Sur R1 : `show ipv6 dhcp pool`. Le pool `OPTIONS`, avec ses options. **Aucune adresse n'est distribuée** : `show ipv6 dhcp binding` est vide.

## Partie B — DHCPv6 avec état

### R1

```text
configure terminal
ipv6 dhcp pool ETAT
 address prefix 2001:db8:10:1::/64 lifetime 3600 1800
 dns-server 2001:db8:10:1::53
 domain-name lab.test
exit
interface FastEthernet0/0
 no ipv6 nd other-config-flag
 ipv6 nd managed-config-flag
 ipv6 nd prefix 2001:db8:10:1::/64 no-autoconfig
 no ipv6 dhcp server OPTIONS
 ipv6 dhcp server ETAT
end
write memory
```

`managed-config-flag` dit aux clients de demander **leur adresse** à DHCPv6. `no-autoconfig` interdit à SLAAC d'en fabriquer une.

### R2

```text
configure terminal
interface FastEthernet0/0
 shutdown
 no ipv6 address autoconfig
 ipv6 address dhcp
 no shutdown
end
```

### Vérification

1. Sur R2 : `show ipv6 interface brief`. L'adresse reçue est dans `2001:DB8:10:1::/64`, attribuée par le serveur.
2. Sur R1 : `show ipv6 dhcp binding`. Une entrée avec l'identifiant du client (DUID), l'adresse attribuée et la durée de validité : c'est l'équivalent de `show ip dhcp binding`.
3. Sur R1 : `show ipv6 dhcp pool` : le nombre de clients actifs.

## Les trois modes

| Mode | Adresse | DNS et options | Indicateur dans l'annonce du routeur |
|---|---|---|---|
| SLAAC seul | Fabriquée par l'hôte | Absentes (ou RDNSS) | aucun |
| DHCPv6 sans état | Fabriquée par l'hôte (SLAAC) | Données par DHCPv6 | `other-config-flag` |
| DHCPv6 avec état | Donnée par le serveur | Données par DHCPv6 | `managed-config-flag` |

## À retenir

En IPv6, le **routeur** annonce le mode à utiliser dans ses RA. DHCPv6 n'indique pas la passerelle : elle vient toujours de l'annonce du routeur.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| R2 n'obtient pas d'adresse | `ipv6 unicast-routing` sur R1 ? Les RA partent-elles (`show ipv6 interface` sur R1) ? |
| R2 n'a pas de DNS | `ipv6 dhcp server` est-il sur l'interface ? `other-config-flag` est-il présent (partie A) ? |
| En partie B, R2 prend encore une adresse SLAAC | `no-autoconfig` est-il appliqué ? Fais un `shutdown` / `no shutdown` sur R2. |

**Suite : [lab 06](lab-06-avance-depannage-ipv6.md).**
