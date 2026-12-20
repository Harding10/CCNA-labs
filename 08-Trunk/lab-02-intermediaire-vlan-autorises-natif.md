# Lab 02 — VLAN autorisés et VLAN natif

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-TRUNKING-7C3AED?style=for-the-badge" alt="Domaine trunking">
</div>

**Niveau : Intermédiaire**

## Objectif

Limiter les VLAN qui passent sur un trunk, changer le VLAN natif, et observer ce que produit un VLAN natif différent aux deux extrémités.

## Topologie

Celle du [lab 01](lab-01-junior-trunk-802-1q.md) : SW1, SW2, PC-A et PC-B (VLAN 10), PC-C et PC-D (VLAN 20).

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
interface GigabitEthernet0/0
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20,99
end
write memory
```

### SW2 (ajouts)

```text
configure terminal
vlan 99
 name NATIF
exit
interface GigabitEthernet0/0
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20,99
end
write memory
```

## Vérification

### Partie 1 — VLAN natif

1. Sur SW1 : `show interfaces trunk`. Le VLAN natif de `Gi0/0` est `99`.
2. `PC-A> ping 192.0.2.11 -c 2` et `PC-C> ping 198.51.100.11 -c 2` : toujours des succès.

### Partie 2 — Limiter les VLAN

1. Sur SW1 : `interface GigabitEthernet0/0` puis `switchport trunk allowed vlan remove 20`.
2. `show interfaces trunk` : la liste des VLAN autorisés ne contient plus le 20.
3. `PC-C> ping 198.51.100.11 -c 2` : **échec**. `PC-A> ping 192.0.2.11 -c 2` : succès, le VLAN 10 n'est pas touché.
4. Remets le VLAN : `switchport trunk allowed vlan add 20`.

### Partie 3 — Désaccord de VLAN natif

1. Sur SW2 : `interface GigabitEthernet0/0` puis `switchport trunk native vlan 1`.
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

**Suite : [lab 03](lab-03-intermediaire-dtp.md).**
