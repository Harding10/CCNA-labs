# Lab 04 — Coût OSPF et route par défaut

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-OSPF-7C3AED?style=for-the-badge" alt="Domaine ospf">
</div>

**Niveau : Intermédiaire**

## Objectif

Comprendre comment OSPF choisit entre deux chemins (le coût), influencer ce choix, puis faire annoncer une route par défaut aux autres routeurs.

## Scénario professionnel

Vous êtes administrateur réseau d'un cœur triangulaire reliant R1 (`192.0.2.0/24`), R2 (`198.51.100.0/24`) et R3 (`203.0.113.0/24`) via les liaisons `10.0.12.0/30`, `10.0.23.0/30` et `10.0.13.0/30`. Votre direction vous demande de piloter les flux entre R1 et R3, d'adapter le calcul des coûts aux interfaces Gigabit et de distribuer la sortie Internet hébergée sur R2 à tout le domaine OSPF.

Votre mission consiste à :

1. Vérifier le chemin le plus court choisi par défaut entre R1 et R3 et son coût cumulé.
2. Augmenter le coût de `GigabitEthernet1/0` à `100` sur R1 et R3 afin de détourner le trafic par R2, puis rétablir le lien.
3. Configurer `auto-cost reference-bandwidth 10000` de manière homogène sur les trois routeurs.
4. Diffuser une route par défaut `0.0.0.0/0` depuis R2 grâce à `default-information originate` et vérifier sa réception sur R1 et R3.

## Topologie

Un triangle de trois routeurs.

```text
              R2 (Lo0)
           (f0/0)  (g1/0)
              │        │
           (f0/0)  (f0/0)
R1 (Lo0) ──(g1/0)────(g1/0)── R3 (Lo0)
```

Détail : `R1 f0/0` ↔ `R2 f0/0`, `R2 g1/0` ↔ `R3 f0/0`, `R1 g1/0` ↔ `R3 g1/0`.

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `10.0.12.1/30` |
| R1 | g1/0 | `10.0.13.1/30` |
| R1 | Loopback0 | `192.0.2.1/24` |
| R2 | f0/0 | `10.0.12.2/30` |
| R2 | g1/0 | `10.0.23.1/30` |
| R2 | Loopback0 | `198.51.100.1/24` |
| R3 | f0/0 | `10.0.23.2/30` |
| R3 | g1/0 | `10.0.13.2/30` |
| R3 | Loopback0 | `203.0.113.1/24` |

## Prérequis

[Lab 02](lab-02-intermediaire-router-id-passive.md).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface Loopback0
 ip address 192.0.2.1 255.255.255.0
 ip ospf network point-to-point
exit
interface FastEthernet0/0
 ip address 10.0.12.1 255.255.255.252
 no shutdown
exit
interface GigabitEthernet1/0
 ip address 10.0.13.1 255.255.255.252
 no shutdown
exit
router ospf 1
 router-id 1.1.1.1
 network 10.0.12.0 0.0.0.3 area 0
 network 10.0.13.0 0.0.0.3 area 0
 network 192.0.2.0 0.0.0.255 area 0
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
interface Loopback0
 ip address 198.51.100.1 255.255.255.0
 ip ospf network point-to-point
exit
interface FastEthernet0/0
 ip address 10.0.12.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet1/0
 ip address 10.0.23.1 255.255.255.252
 no shutdown
exit
router ospf 1
 router-id 2.2.2.2
 network 10.0.12.0 0.0.0.3 area 0
 network 10.0.23.0 0.0.0.3 area 0
 network 198.51.100.0 0.0.0.255 area 0
end
write memory
```

### R3

```text
enable
configure terminal
hostname R3
interface Loopback0
 ip address 203.0.113.1 255.255.255.0
 ip ospf network point-to-point
exit
interface FastEthernet0/0
 ip address 10.0.23.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet1/0
 ip address 10.0.13.2 255.255.255.252
 no shutdown
exit
router ospf 1
 router-id 3.3.3.3
 network 10.0.23.0 0.0.0.3 area 0
 network 10.0.13.0 0.0.0.3 area 0
 network 203.0.113.0 0.0.0.255 area 0
end
write memory
```

## Manipulation

### Partie 1 — Le chemin le plus court

1. Sur R1 : `show ip route 203.0.113.0`. La route passe par `10.0.13.2` (le lien direct), avec un coût de `2` : 1 pour le lien, 1 pour la loopback.
2. Sur R1 : `traceroute 203.0.113.1 source Loopback0` : un seul saut, R3 directement.

### Partie 2 — Rendre le lien direct coûteux

Sur R1 **et** sur R3 :

```text
configure terminal
interface GigabitEthernet1/0
 ip ospf cost 100
end
```

1. Sur R1 : `show ip route 203.0.113.0`. La route passe maintenant par `10.0.12.2` (via R2), coût `3`.
2. `traceroute 203.0.113.1 source Loopback0` : deux sauts, `10.0.12.2` (R2) puis R3.
3. `show ip ospf interface brief` : le coût de `g1/0` est `100`.

Retire la modification : `no ip ospf cost` sur les deux interfaces.

### Partie 3 — Bande passante de référence

Par défaut, OSPF calcule le coût comme `100 Mbit/s ÷ débit de l'interface` : un lien Gigabit et un lien Fast Ethernet auraient donc le même coût minimal de 1. Sur **R1, R2 et R3** :

```text
configure terminal
router ospf 1
 auto-cost reference-bandwidth 10000
end
```

IOS affiche un avertissement : à faire sur tous les routeurs. `show ip ospf interface brief` montre maintenant un coût de `10` pour les interfaces Gigabit.

### Partie 4 — Annoncer une route par défaut

Sur R2, qui représente la sortie vers Internet :

```text
configure terminal
ip route 0.0.0.0 0.0.0.0 Null0
router ospf 1
 default-information originate
end
```

1. Sur R1 et R3 : `show ip route ospf`. Une ligne `O*E2  0.0.0.0/0 [110/1]` via R2 (ou le chemin le plus court).
2. `show ip route` en tête : `Gateway of last resort is ... to network 0.0.0.0`.

`E2` signifie route externe : son coût n'augmente pas le long du chemin.

## À retenir

- Le coût d'un chemin est la **somme** des coûts des interfaces de sortie traversées.
- `ip ospf cost` sert à forcer un chemin ; `auto-cost reference-bandwidth` adapte le calcul aux liens rapides, identique partout.
- `default-information originate` fait annoncer la route par défaut du routeur de bordure à tout le monde.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le chemin ne change pas après `ip ospf cost` | La commande est-elle des **deux** côtés du lien ? `show ip ospf interface brief` pour lire le coût. |
| Pas de route par défaut chez R1 et R3 | R2 a-t-il une route `0.0.0.0/0` dans sa table ? `default-information originate` en a besoin (ou `always`). |

**Suite : [lab 05](lab-05-avance-depannage-ospf.md).**
