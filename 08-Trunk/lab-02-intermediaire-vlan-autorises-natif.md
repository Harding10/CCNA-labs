# Lab 02 — VLAN autorisés et VLAN natif

<div align="center">
  <img src="https://img.shields.io/badge/LAB-02-2563EB?style=for-the-badge" alt="Lab 02">
  <img src="https://img.shields.io/badge/NIVEAU-INTERM%C3%89DIAIRE-D97706?style=for-the-badge" alt="Niveau intermédiaire">
  <img src="https://img.shields.io/badge/DOMAINE-TRUNKING-7C3AED?style=for-the-badge" alt="Domaine trunking">
</div>

**Niveau : Intermédiaire**

## Objectif

Limiter les VLAN qui passent sur un trunk, changer le VLAN natif, et observer ce que produit un VLAN natif différent aux deux extrémités.

## Scénario professionnel

Vous êtes administrateur réseau et vous durcissez le trunk `e0/0` entre SW1 et SW2 après un audit de sécurité. Il recommande d'abandonner le VLAN 1 comme VLAN natif et de filtrer les VLAN autorisés. Vous devez migrer vers le VLAN natif 99 (`NATIF`) et observer l'effet d'un désaccord.

Votre mission consiste à :

1. Créer le VLAN 99 (`NATIF`) sur SW1 et SW2 et l'appliquer comme VLAN natif sur `e0/0`.
2. Vérifier la continuité des pings sur les VLAN 10 et 20.
3. Retirer puis réajouter le VLAN 20 de la liste autorisée pour mesurer l'impact.
4. Provoquer un désaccord de VLAN natif sur SW2, lire les alertes console, puis rétablir la cohérence.

## Topologie

Celle du [lab 01](lab-01-junior-trunk-802-1q.md) : SW1, SW2, PC-1 et PC-2 (VLAN 10), PC-3 et PC-4 (VLAN 20).

## Prérequis

[Lab 01](lab-01-junior-trunk-802-1q.md).

## Configuration

Reprends la configuration complète du lab 01 pour SW1, SW2 et les PC, puis applique les ajouts ci-dessous.

### SW1 (ajouts)

```text
configure terminal
vlan 99
 name NATIF
exit
interface Ethernet0/0
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20,99
end
write memory
```

**Explication :**

- `vlan 99` / `name NATIF` : crée un VLAN dédié au trafic non étiqueté afin de ne plus utiliser le VLAN 1.
- `switchport trunk native vlan 99` : définit le VLAN 99 comme VLAN natif sur `Ethernet0/0` (à aligner sur SW1 et SW2).
- `switchport trunk allowed vlan 10,20,99` : autorise les VLAN de données et le nouveau VLAN natif sur le trunk.

### SW2 (ajouts)

```text
configure terminal
vlan 99
 name NATIF
exit
interface Ethernet0/0
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20,99
end
write memory
```

## Vérification

### Partie 1 — VLAN natif

1. Sur SW1 : `show interfaces trunk`. Le VLAN natif de `e0/0` est `99`.
2. `PC-1> ping 192.0.2.11 -c 2` et `PC-3> ping 198.51.100.11 -c 2` : toujours des succès.

### Partie 2 — Limiter les VLAN

1. Sur SW1 : `interface Ethernet0/0` puis `switchport trunk allowed vlan remove 20`.
2. `show interfaces trunk` : la liste des VLAN autorisés ne contient plus le 20.
3. `PC-3> ping 198.51.100.11 -c 2` : **échec**. `PC-1> ping 192.0.2.11 -c 2` : succès, le VLAN 10 n'est pas touché.
4. Remets le VLAN : `switchport trunk allowed vlan add 20`.

### Partie 3 — Désaccord de VLAN natif

1. Sur SW2 : `interface Ethernet0/0` puis `switchport trunk native vlan 1`.
2. Observe la console des deux switches : un message CDP signale un **VLAN natif différent** (`%CDP-4-NATIVE_VLAN_MISMATCH`). Selon l'image, un message de Spanning Tree (`%SPANTREE-2-RECV_PVID_ERR`) peut apparaître aussi.
3. Les pings des VLAN 10 et 20 réussissent peut-être encore : seul le trafic du VLAN natif est mal interprété. C'est ce qui rend cette erreur trompeuse.
4. Remets l'accord : sur SW2, `switchport trunk native vlan 99`.

## À retenir

- `allowed vlan` décide de ce qui traverse le trunk : un VLAN absent de la liste est coupé.
- Le VLAN natif est le VLAN dont les trames ne sont pas étiquetées. Il doit être identique des deux côtés. Un VLAN natif différent du VLAN 1, et inutilisé par les PC, est une bonne pratique de sécurité.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Plus rien ne passe après `allowed vlan` | Tu as écrit `allowed vlan 10` au lieu de `add` : la commande **remplace** la liste. Utilise `add` ou `remove`. |
| Pas de message de désaccord | CDP est actif par défaut ; vérifie `show cdp neighbors`. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Créer le VLAN 99 (`NATIF`) et le configurer comme VLAN natif sur `Ethernet0/0` des deux switches.
- [ ] Vérifier avec `show interfaces trunk` que le VLAN natif est `99` et que les pings des VLAN 10 et 20 réussissent.
- [ ] Retirer temporairement le VLAN 20 avec `switchport trunk allowed vlan remove 20`, constater l'échec PC-3→PC-4, puis le réajouter avec `add 20`.
- [ ] Provoquer un désaccord de VLAN natif sur SW2, identifier l'alerte console (`NATIVE_VLAN_MISMATCH` / `RECV_PVID_ERR`), puis rétablir `99`.

**Résultat attendu :** le trunk transporte uniquement les VLAN autorisés 10, 20 et 99 avec un VLAN natif 99 cohérent sur SW1 et SW2.

**Suite : [lab 03](lab-03-intermediaire-dtp.md).**
