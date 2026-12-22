# Lab 03 — Routage statique IPv6

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

**Niveau : Intermédiaire**

## Objectif

Relier deux LAN IPv6 avec des routes statiques : route vers un réseau, route par défaut, et route qui désigne un voisin par son adresse locale au lien.

## Scénario professionnel

Vous êtes administrateur réseau et deux sites pilotes IPv6 (`2001:db8:10:1::/64` et `2001:db8:10:2::/64`) viennent d'être interconnectés via la liaison `2001:db8:12::/64` entre R1 et R2. En l'absence de protocole de routage dynamique, les deux équipes doivent pouvoir communiquer rapidement par routage statique.

Votre mission consiste à :

1. Configurer l'adressage IPv6 (global et `link-local`) sur R1, R2, PC-1 et PC-2.
2. Mettre en place des routes statiques bidirectionnelles pour relier les deux LAN.
3. Tester la connectivité et vérifier le chemin suivi avec `trace` et `show ipv6 route`.
4. Expérimenter les variantes par défaut (`::/0`) et avec prochain saut `FE80::2` en précisant l'interface de sortie.

## Topologie

La maquette commune du [README](README.md).

```text
PC-1 ─ SW-1 ─(e0/0) R1 (g1/0)────(f0/0) R2 (g1/0) ─ SW-2 ─ PC-2
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `2001:db8:10:1::1/64` |
| R1 | g1/0 | `2001:db8:12::1/64` (locale au lien : `FE80::1`) |
| R2 | f0/0 | `2001:db8:12::2/64` (locale au lien : `FE80::2`) |
| R2 | g1/0 | `2001:db8:10:2::1/64` |
| PC-1 | e0 | `2001:db8:10:1::10/64`, passerelle `2001:db8:10:1::1` |
| PC-2 | e0 | `2001:db8:10:2::10/64`, passerelle `2001:db8:10:2::1` |

## Prérequis

[Routage statique IPv4, lab 02](../13-Routage-statique/lab-02-junior-routes-statiques-3-routeurs.md) et [lab 02](lab-02-junior-eui64-slaac.md).

## Configuration

### SW-1 et SW-2

```text
enable
configure terminal
hostname SW-1
interface range Ethernet0/0 - 1
 switchport mode access
 no shutdown
exit
interface Ethernet0/1
 spanning-tree portfast
end
write memory
```

Même configuration sur SW-2 avec `hostname SW-2`.

### R1

```text
enable
configure terminal
hostname R1
ipv6 unicast-routing
interface FastEthernet0/0
 description LAN-A
 ipv6 address 2001:db8:10:1::1/64
 no shutdown
exit
interface GigabitEthernet1/0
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
interface FastEthernet0/0
 description VERS-R1
 ipv6 address 2001:db8:12::2/64
 ipv6 address FE80::2 link-local
 no shutdown
exit
interface GigabitEthernet1/0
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
PC-1> ip 2001:db8:10:1::10/64 2001:db8:10:1::1
PC-2> ip 2001:db8:10:2::10/64 2001:db8:10:2::1
```

Si ton VPCS refuse la passerelle sur la commande `ip`, utilise `ip auto` : le PC apprend sa passerelle par les annonces du routeur.

## Vérification

1. Sur R1 : `show ipv6 route`. Les codes : `C` (réseau connecté), `L` (adresse locale), `S` (statique). Une ligne `S  2001:DB8:10:2::/64 [1/0] via 2001:DB8:12::2`.
2. `PC-1> ping 2001:db8:10:2::10 -c 3` : succès.
3. `PC-1> trace 2001:db8:10:2::10` : trois sauts, `2001:db8:10:1::1`, `2001:db8:12::2`, puis `2001:db8:10:2::10`.
4. Sur R1 : `show ipv6 neighbors` : R2 est listé comme voisin sur `g1/0`.

## Variante 1 — Route par défaut

Sur R1, remplace la route vers le LAN B par une route par défaut :

```text
configure terminal
no ipv6 route 2001:db8:10:2::/64 2001:db8:12::2
ipv6 route ::/0 2001:db8:12::2
end
```

`::/0` joue le rôle de `0.0.0.0/0`. `show ipv6 route` affiche `S  ::/0`. Le ping de PC-1 vers PC-2 répond toujours.

## Variante 2 — Voisin désigné par son adresse locale au lien

Une adresse locale au lien n'a de sens que sur **un** lien : il faut préciser l'interface de sortie.

```text
configure terminal
no ipv6 route ::/0 2001:db8:12::2
ipv6 route 2001:db8:10:2::/64 GigabitEthernet1/0 FE80::2
end
```

`show ipv6 route` : `via FE80::2, GigabitEthernet1/0`. Le ping fonctionne. Si tu retires `GigabitEthernet1/0`, IOS refuse la commande.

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
