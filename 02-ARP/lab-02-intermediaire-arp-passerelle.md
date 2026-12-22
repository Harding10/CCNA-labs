# Lab 02 — ARP et passerelle : deux réseaux

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ARP-7C3AED?style=for-the-badge" alt="Domaine arp">
</div>

**Niveau : Intermédiaire**

## Objectif

Comprendre qu'un PC ne demande en ARP que l'adresse MAC de sa **passerelle** quand il parle à un autre réseau, et que la destination finale n'apparaît jamais dans sa table ARP.

## Scénario professionnel

Vous êtes technicien réseau dans une entreprise dont le routeur `R1` relie deux sous-réseaux : `192.0.2.0/24` (côté `PC-1` et `SW-1`) et `198.51.100.0/24` (côté `PC-2` et `SW-2`). Un collègue s'étonne de ne pas voir l'adresse de `PC-2` dans la table ARP de `PC-1` alors que les deux postes communiquent normalement.

Votre mission consiste à :

1. Mettre en place l'adressage et la connectivité entre `PC-1` et `PC-2` à travers `R1`.
2. Vider le cache ARP de `PC-1`, lancer un ping vers `198.51.100.10`, puis inspecter sa table ARP.
3. Comparer l'adresse MAC enregistrée pour `192.0.2.1` avec celle de l'interface `FastEthernet0/0` de `R1`.
4. Vérifier les tables ARP de `R1` et de `PC-2` pour confirmer le comportement couche 2 à chaque saut.

## Topologie

```text
PC-1 ──(e0/1)── SW-1 ──(e0/0)── (f0/0) R1 (g1/0) ──(e0/0)── SW-2 ──(e0/1)── PC-2
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` |
| R1 | g1/0 | `198.51.100.1/24` |
| PC-1 | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-2 | e0 | `198.51.100.10/24`, passerelle `198.51.100.1` |

## Prérequis

[Lab 01](lab-01-junior-observer-arp.md) et [Ping-ICMP, lab 03](../01-Ping-ICMP/lab-03-junior-ping-passerelle.md).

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

Même configuration sur SW-2, en remplaçant le nom par `SW-2`.

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet1/0
 ip address 198.51.100.1 255.255.255.0
 no shutdown
end
write memory
```

### PC-1 et PC-2

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
PC-2> ip 198.51.100.10/24 198.51.100.1
```

## Vérification

1. `PC-1> clear arp`, puis `ping 198.51.100.10 -c 2`, puis `arp`.
   La table de PC-1 contient **`192.0.2.1`** (la passerelle) et **pas** `198.51.100.10`.
2. Sur R1 : `show interfaces FastEthernet0/0 | include address`. Note l'adresse MAC de R1 sur ce port (`address is ...`).
3. Compare avec l'entrée `192.0.2.1` de la table ARP de PC-1 : c'est la **même MAC**.
4. Sur R1 : `show ip arp`. Il contient `192.0.2.10` (PC-1) **et** `198.51.100.10` (PC-2), chacun côté de son interface.
5. Sur PC-2 : `arp`. Elle ne contient que `198.51.100.1`.

## À retenir

Dans le paquet de PC-1 vers PC-2 :

| Champ | Valeur |
|---|---|
| IP destination | `198.51.100.10` (PC-2) |
| MAC destination | MAC de R1 côté `192.0.2.1` (la passerelle) |

L'adresse IP vise la destination finale. L'adresse MAC vise le prochain saut.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `arp` ne contient pas la passerelle | `show ip` sur le PC : une passerelle est-elle définie ? |
| Le ping échoue | `show ip interface brief` sur R1, puis `ping` vers la passerelle seule. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Configurer `R1`, `SW-1`, `SW-2`, `PC-1` et `PC-2` sur les réseaux `192.0.2.0/24` et `198.51.100.0/24`.
- [ ] Vider le cache ARP de `PC-1`, lancer `ping 198.51.100.10 -c 2` et vérifier que seule la passerelle `192.0.2.1` apparaît dans `arp`.
- [ ] Confirmer avec `show interfaces FastEthernet0/0 | include address` que la MAC associée à `192.0.2.1` est celle de `R1`.
- [ ] Vérifier dans `show ip arp` sur `R1` la présence des entrées de `PC-1` et `PC-2`.
- [ ] Expliquer la différence entre l'adresse IP de destination (finale) et l'adresse MAC de destination (prochain saut).

**Résultat attendu :** `PC-1` joint `PC-2` à travers `R1` et sa table ARP ne contient que l'adresse MAC de sa passerelle par défaut.

**Suite : [lab 03](lab-03-avance-depannage-arp.md).**
