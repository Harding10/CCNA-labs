# Lab 01 — Observer Spanning Tree

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STP-7C3AED?style=for-the-badge" alt="Domaine stp">
</div>

**Niveau : Junior**

## Objectif

Sur trois switches en triangle, trouver le root bridge, le rôle de chaque port, et voir quel port STP bloque pour éviter la boucle.

## Topologie

La maquette commune du [README](README.md) : SW1, SW2, SW3 en triangle, PC-A à PC-D.

## Prérequis

[Trunk, lab 01](../08-Trunk/lab-01-junior-trunk-802-1q.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
vlan 20
 name INVITES
exit
interface range GigabitEthernet0/0 - 1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
exit
interface GigabitEthernet0/2
 description PC-A
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
end
write memory
```

### SW2

```text
enable
configure terminal
hostname SW2
vlan 10
 name BUREAU
vlan 20
 name INVITES
exit
interface range GigabitEthernet0/0 - 1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
exit
interface GigabitEthernet0/2
 description PC-C
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
end
write memory
```

### SW3

```text
enable
configure terminal
hostname SW3
vlan 10
 name BUREAU
vlan 20
 name INVITES
exit
interface range GigabitEthernet0/0 - 1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
exit
interface GigabitEthernet0/2
 description PC-B
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface GigabitEthernet0/3
 description PC-D
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
end
write memory
```

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

### PC

```text
PC-A> ip 192.0.2.10/24
PC-B> ip 192.0.2.11/24
PC-C> ip 198.51.100.10/24
PC-D> ip 198.51.100.11/24
```

## Vérification

Attends environ 50 secondes après le démarrage : STP doit converger.

1. Sur chaque switch : `show spanning-tree vlan 10`. Repère la ligne **`This bridge is the root`** : un seul switch l'affiche. C'est le root bridge. Ton root dépend des adresses MAC de ta maquette.
2. Sur chaque switch, lis le tableau des interfaces : `Role` et `Sts`.
   - Le root bridge n'a que des ports `Desg FWD` (désignés, en transmission).
   - Chaque autre switch a **un** port `Root FWD` : le chemin le plus court vers le root.
   - Sur les liens restants, un côté est `Desg FWD`. Le côté opposé du lien le moins prioritaire est **`Altn BLK`** : c'est le port bloqué qui casse la boucle.
3. Remplis ce tableau pour le VLAN 10 :

| Switch | `Gi0/0` | `Gi0/1` |
|---|---|---|
| SW1 | | |
| SW2 | | |
| SW3 | | |

4. `PC-A> ping 192.0.2.11 -c 2` : succès, malgré le port bloqué.

### Voir le basculement

1. `PC-A> ping 192.0.2.11 -t` (envoi continu) et note par où passe le trafic : le chemin n'utilise pas le lien bloqué.
2. Coupe un lien actif entre deux switches (`shutdown` côté switch).
3. Le ping se coupe plusieurs secondes (jusqu'à environ 50 s avec le STP classique), puis reprend : le port `Altn BLK` est passé en `FWD`.
4. Remets `no shutdown`.

## À retenir

STP élit un root bridge (priorité la plus basse, puis MAC la plus basse), puis chaque switch garde le meilleur chemin vers lui et bloque les autres.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Tous les ports sont `LIS` ou `LRN` | Attends : STP n'a pas fini sa convergence. |
| Aucun port bloqué | Un lien est-il coupé ? `show interfaces trunk` doit montrer 2 trunks sur chaque switch. |

**Suite : [lab 02](lab-02-intermediaire-root-bridge.md).**
