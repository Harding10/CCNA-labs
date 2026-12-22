# Lab 03 — LACP, PAgP et mode `on`

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ETHERCHANNEL-7C3AED?style=for-the-badge" alt="Domaine etherchannel">
</div>

**Niveau : Intermédiaire**

## Objectif

Savoir quelles combinaisons de modes forment un EtherChannel, en les testant une par une, et comprendre pourquoi le mode `on` est dangereux.

## Scénario professionnel

Vous êtes administrateur réseau dans un parc multi-constructeurs où cohabitent LACP, PAgP et le mode forcé `on`, source d'incidents en maintenance. Sur une maquette reliant SW1 et SW2 (`e0/0` et `e0/1`), vous devez valider chaque combinaison afin de justifier la standardisation vers LACP.

Votre mission consiste à :

1. Configurer `e0/0-1` en mode trunk sur SW1 et SW2.
2. Tester les huit combinaisons de modes (`active`, `passive`, `desirable`, `auto`, `on`).
3. Relever dans `show etherchannel summary` les couples qui forment un canal (`Po1(SU)`, ports `P`).
4. Documenter les risques du mode `on` et retenir LACP `active` comme standard.

## Topologie

Deux switches, deux câbles. Pas de PC : on lit l'état du canal.

```text
SW1 ──(e0/0)────(e0/0)── SW2
    ──(e0/1)────(e0/1)──
```

## Prérequis

[Lab 02](lab-02-intermediaire-etherchannel-trunk.md).

## Les modes

| Protocole | Modes | Sens |
|---|---|---|
| LACP (standard IEEE) | `active`, `passive` | `active` propose, `passive` répond |
| PAgP (propriétaire Cisco) | `desirable`, `auto` | `desirable` propose, `auto` répond |
| Aucun | `on` | Force le canal, sans négocier |

## Configuration de départ

### SW1 et SW2

```text
enable
configure terminal
hostname SW1
interface range Ethernet0/0 - 1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 no shutdown
end
```

(Remplace `SW1` par `SW2` sur le deuxième switch.)

## Manipulation

Pour chaque ligne du tableau, applique les modes sur les deux switches, attends quelques secondes, puis lis `show etherchannel summary`.

Pour changer de mode proprement, sur chaque switch :

```text
configure terminal
interface range Ethernet0/0 - 1
 no channel-group 1
 channel-group 1 mode <mode>
end
```

| # | SW1 | SW2 | Résultat attendu |
|---|---|---|---|
| 1 | `active` | `passive` | **Canal formé** (LACP) : `Po1(SU)`, ports `P` |
| 2 | `active` | `active` | **Canal formé** |
| 3 | `passive` | `passive` | **Aucun canal** : personne ne propose. Ports `I` |
| 4 | `desirable` | `auto` | **Canal formé** (PAgP) |
| 5 | `auto` | `auto` | **Aucun canal** |
| 6 | `active` | `desirable` | **Aucun canal** : deux protocoles différents |
| 7 | `on` | `on` | **Canal formé** (sans négociation) |
| 8 | `on` | `active` | **Aucun canal** : un côté ne négocie pas |

Si ton image ne reproduit pas exactement un résultat (le comportement de PAgP varie selon l'image), note ce que tu observes.

## Pourquoi éviter `on`

Avec `on`, aucun protocole ne vérifie que les deux côtés sont d'accord : une erreur de câblage ou de configuration forme un canal à moitié, et peut créer une boucle. LACP détecte et refuse ces cas.

## Bonne pratique

Utilise **LACP** (`active` des deux côtés) : c'est le standard, il fonctionne entre marques différentes.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le canal reste en défaut après un changement | Retire d'abord `no channel-group 1`, comme indiqué, puis recrée. |
| Un port reste en `s` | Les ports membres n'ont pas la même configuration (VLAN autorisés, mode). |

**Suite : [lab 04](lab-04-intermediaire-etherchannel-couche-3.md).**
