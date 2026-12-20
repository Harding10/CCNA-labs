# Lab 03 — Routage statique IPv6

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

**Niveau : Intermédiaire**

## Objectif

Relier deux LAN IPv6 avec des routes statiques : route vers un réseau, route par défaut, et route qui désigne un voisin par son adresse locale au lien.

## Topologie

La maquette commune du [README](README.md).

```text
PC-A ─ SW-A ─(Gi0/0) R1 (Gi0/1)────(Gi0/0) R2 (Gi0/1) ─ SW-B ─ PC-B
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `2001:db8:10:1::1/64` |
| R1 | Gi0/1 | `2001:db8:12::1/64` (locale au lien : `FE80::1`) |
| R2 | Gi0/0 | `2001:db8:12::2/64` (locale au lien : `FE80::2`) |
| R2 | Gi0/1 | `2001:db8:10:2::1/64` |
| PC-A | e0 | `2001:db8:10:1::10/64`, passerelle `2001:db8:10:1::1` |
| PC-B | e0 | `2001:db8:10:2::10/64`, passerelle `2001:db8:10:2::1` |

## Prérequis

[Routage statique IPv4, lab 02](../13-Routage-statique/lab-02-junior-routes-statiques-3-routeurs.md) et [lab 02](lab-02-junior-eui64-slaac.md).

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

Même configuration sur SW-B avec `hostname SW-B`.

### R1

```text
enable
configure terminal
hostname R1
ipv6 unicast-routing
interface GigabitEthernet0/0
 description LAN-A
 ipv6 address 2001:db8:10:1::1/64
 no shutdown
exit
interface GigabitEthernet0/1
 description VERS-R2
 ipv6 address 2001:db8:12::1/64
 ipv6 address FE80::1 link-local
 no shutdown
exit
ipv6 route 2001:db8:10:2::/64 2001:db8:12::2
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
ipv6 unicast-routing
interface GigabitEthernet0/0
 description VERS-R1
 ipv6 address 2001:db8:12::2/64
 ipv6 address FE80::2 link-local
 no shutdown
exit
interface GigabitEthernet0/1
 description LAN-B
 ipv6 address 2001:db8:10:2::1/64
 no shutdown
exit
ipv6 route 2001:db8:10:1::/64 2001:db8:12::1
end
write memory
```

### PC

```text
PC-A> ip 2001:db8:10:1::10/64 2001:db8:10:1::1
PC-B> ip 2001:db8:10:2::10/64 2001:db8:10:2::1
```

Si ton VPCS refuse la passerelle sur la commande `ip`, utilise `ip auto` : le PC apprend sa passerelle par les annonces du routeur.

## Vérification

1. Sur R1 : `show ipv6 route`. Les codes : `C` (réseau connecté), `L` (adresse locale), `S` (statique). Une ligne `S  2001:DB8:10:2::/64 [1/0] via 2001:DB8:12::2`.
2. `PC-A> ping 2001:db8:10:2::10 -c 3` : succès.
3. `PC-A> trace 2001:db8:10:2::10` : trois sauts, `2001:db8:10:1::1`, `2001:db8:12::2`, puis `2001:db8:10:2::10`.
4. Sur R1 : `show ipv6 neighbors` : R2 est listé comme voisin sur `Gi0/1`.

## Variante 1 — Route par défaut

Sur R1, remplace la route vers le LAN B par une route par défaut :

```text
configure terminal
no ipv6 route 2001:db8:10:2::/64 2001:db8:12::2
ipv6 route ::/0 2001:db8:12::2
end
```

`::/0` joue le rôle de `0.0.0.0/0`. `show ipv6 route` affiche `S  ::/0`. Le ping de PC-A vers PC-B répond toujours.

## Variante 2 — Voisin désigné par son adresse locale au lien

Une adresse locale au lien n'a de sens que sur **un** lien : il faut préciser l'interface de sortie.

```text
configure terminal
no ipv6 route ::/0 2001:db8:12::2
ipv6 route 2001:db8:10:2::/64 GigabitEthernet0/1 FE80::2
end
```

`show ipv6 route` : `via FE80::2, GigabitEthernet0/1`. Le ping fonctionne. Si tu retires `GigabitEthernet0/1`, IOS refuse la commande.

## À retenir

- Même logique qu'en IPv4 : une route par réseau, aller **et** retour, et la route la plus précise gagne.
- `ipv6 unicast-routing` est indispensable pour qu'un routeur transmette de l'IPv6.
- Un prochain saut en `FE80::` s'écrit toujours avec son interface.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le ping échoue | `show ipv6 route` sur les deux routeurs : le réseau opposé est-il présent ? `ipv6 unicast-routing` actif ? |
| `trace` s'arrête sur R2 | R2 a-t-il la route de retour vers `2001:db8:10:1::/64` ? |

**Suite : [lab 04](lab-04-intermediaire-ospfv3.md).**
