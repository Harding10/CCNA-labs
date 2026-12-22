# Lab 03 — Lire et diagnostiquer l'état des interfaces

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

**Niveau : Intermédiaire**

## Objectif

Savoir lire `show interfaces status` et `show ip interface brief`, et retrouver la cause d'une interface qui ne fonctionne pas : arrêtée, sans câble, ou dans un VLAN supprimé.

## Scénario professionnel

Vous êtes technicien réseau au support d'un bureau où `PC-1` et `PC-2` (`192.0.2.0/24`) sont raccordés au routeur `R1` via le switch `SW1` dans le VLAN 10 (`BUREAU`). Plusieurs appels utilisateurs signalent des coupures soudaines sur des postes différents, et votre responsable vous demande d'intervenir rapidement en vous appuyant sur les états d'interface.

Votre mission consiste à :

1. Déployer le VLAN 10 sur `SW1`, configurer `R1` et les deux postes, puis relever l'état de référence des interfaces.
2. Reproduire successivement les trois pannes décrites (arrêt administratif, perte de lien physique, suppression de VLAN).
3. Comparer les sorties de `show ip interface brief`, `show interfaces status` et `show vlan brief` pour différencier chaque cause.
4. Rétablir le fonctionnement normal après chaque diagnostic.

## Topologie

```text
PC-1 ──(e0/1)── SW1 ──(e0/2)── PC-2
                  │
               (e0/0)
                  │
                  R1 (f0/0)
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` |
| PC-1 | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-2 | e0 | `192.0.2.11/24`, passerelle `192.0.2.1` |

## Prérequis

[Lab 01](lab-01-junior-configuration-switch.md) et [lab 02](lab-02-junior-table-mac.md).

## Configuration

### SW1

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

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
write memory
```

### PC-1 et PC-2

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
PC-2> ip 192.0.2.11/24 192.0.2.1
```

## Vérification de l'état normal

1. Sur SW1 : `show interfaces status`. Les trois ports sont `connected`, VLAN `10`.
2. Sur SW1 : `show ip interface brief`. `Status` et `Protocol` valent `up` pour les trois ports.
3. Sur SW1 : `show interfaces Ethernet0/1`. Lis la première ligne : `Ethernet0/1 is up, line protocol is up`.

## Les états à connaître

| `show ip interface brief` | `show interfaces status` | Cause habituelle |
|---|---|---|
| `administratively down` / `down` | `disabled` | Le port a reçu `shutdown` |
| `down` / `down` | `notconnect` | Pas de câble, ou équipement éteint en face |
| `up` / `up` | `connected` | Normal |
| `up` / `up` | `connected` avec un VLAN `inactive` ailleurs | Voir panne 3 |
| (port affiché) | `err-disabled` | Le port a été coupé par une protection (port security, BPDU Guard…) |

## Trois pannes à diagnostiquer

Fais-les une par une, puis remets l'état normal.

### Panne 1

Sur SW1 : `interface Ethernet0/2` puis `shutdown`. PC-2 ne répond plus.
**À relever :** l'état dans `show ip interface brief` et dans `show interfaces status`.

### Panne 2

Dans GNS3, supprime le lien entre PC-1 et SW1. PC-1 ne répond plus.
**À relever :** l'état de `g1/0`. Compare avec la panne 1 : quelle différence ?

### Panne 3

Sur SW1 : `no vlan 10`. Le VLAN disparaît, mais les ports gardent leur configuration.
**À relever :** `show interfaces status` pour `g1/0` et `g2/0`, puis `show vlan brief`.

## Solutions

### Panne 1

`g2/0` est `administratively down` / `disabled` : un administrateur l'a arrêté. Correction : `no shutdown` sur l'interface.

### Panne 2

`g1/0` est `down` / `notconnect` : pas de signal physique. Aucune ligne de configuration n'est en cause. Correction : recréer le lien dans GNS3.

### Panne 3

Les ports sont toujours `up`, mais leur VLAN apparaît comme `inactive` : ils sont placés dans un VLAN qui n'existe plus, donc aucune trame ne passe. Correction :

```text
configure terminal
vlan 10
 name BUREAU
end
```

## Sur du matériel réel

GNS3 ne peut pas produire d'erreurs physiques. Sur un vrai switch, `show interfaces Ethernet0/1` contient en plus des compteurs :

| Compteur | Signification probable |
|---|---|
| `CRC` | Câble défectueux ou parasites |
| `runts` | Trames trop courtes : souvent un problème de duplex |
| `giants` | Trames trop longues |
| `late collision` | Désadaptation de duplex ou câble trop long |
| `input errors` | Total des erreurs en réception |

Une interface qui affiche un duplex différent de celui de son voisin (`half` d'un côté, `full` de l'autre) produit des `late collision` et un réseau lent.
