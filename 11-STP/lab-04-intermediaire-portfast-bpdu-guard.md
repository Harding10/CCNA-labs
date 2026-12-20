# Lab 04 — PortFast et BPDU Guard

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STP-7C3AED?style=for-the-badge" alt="Domaine stp">
</div>

**Niveau : Intermédiaire**

## Objectif

Accélérer la mise en service des ports de PC avec PortFast, et protéger le réseau avec BPDU Guard : un switch branché par erreur sur un port de PC doit être coupé automatiquement.

## Topologie

```text
PC-A ──(Gi0/2)── SW1 ──(Gi0/3)── SW4  (switch « intrus »)
                  │
               (Gi0/0)
                  │
                 PC-B
```

Détail : PC-A sur `SW1 Gi0/2`, PC-B sur `SW1 Gi0/0`, SW4 relié plus tard à `SW1 Gi0/3`.

| Équipement | Adresse |
|---|---|
| PC-A | `192.0.2.10/24` |
| PC-B | `192.0.2.11/24` |

## Prérequis

[Lab 03](lab-03-intermediaire-rapid-pvst.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
exit
interface GigabitEthernet0/0
 description PC-B
 switchport mode access
 switchport access vlan 10
 no shutdown
exit
interface range GigabitEthernet0/2 - 3
 description PORTS-UTILISATEURS
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
end
write memory
```

### SW4

```text
enable
configure terminal
hostname SW4
end
```

On ne connecte SW4 qu'à l'étape de test.

### PC

```text
PC-A> ip 192.0.2.10/24
PC-B> ip 192.0.2.11/24
```

## Vérification

### Partie 1 — PortFast

1. Sur SW1 : `show spanning-tree interface GigabitEthernet0/2 portfast` : `Portfast is enabled`.
2. Lance `PC-B> ping 192.0.2.10 -t`. Sur SW1, `Gi0/2` : `shutdown` puis `no shutdown`. Le ping reprend presque tout de suite.
3. Retire PortFast : `interface GigabitEthernet0/2` puis `no spanning-tree portfast`. Refais le `shutdown` / `no shutdown` : le port passe par les états d'écoute et d'apprentissage, et le ping reste coupé plusieurs secondes (jusqu'à environ 30 s avec le STP classique).
4. Remets `spanning-tree portfast`.

### Partie 2 — BPDU Guard

1. Branche SW4 sur `SW1 Gi0/3`.
2. SW4 émet des BPDU. Sur la console de SW1, un message apparaît : `%SPANTREE-2-BLOCK_BPDUGUARD`, puis le port passe en `err-disabled`.
3. Sur SW1 : `show interfaces status err-disabled` : `Gi0/3` est listé, avec la cause `bpduguard`.
4. `PC-A` et `PC-B` ne sont pas affectés.

### Récupérer le port

1. Débranche SW4.
2. Sur SW1 : `interface GigabitEthernet0/3` puis `shutdown` et `no shutdown`.

### Récupération automatique (facultatif)

```text
configure terminal
errdisable recovery cause bpduguard
errdisable recovery interval 60
end
```

`show errdisable recovery` indique que le port sera réactivé au bout de 60 secondes.

## À retenir

- **PortFast** : le port d'un PC passe tout de suite en transmission. À réserver aux ports qui n'ont jamais d'autre switch derrière.
- **BPDU Guard** : si un BPDU arrive sur un port PortFast, le port est coupé. À activer sur tous les ports utilisateur.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le port de SW4 n'est pas coupé | `show spanning-tree interface GigabitEthernet0/3 detail` : `Bpdu guard is enabled` apparaît-il ? |
| Le port reste `err-disabled` | Un simple `no shutdown` ne suffit pas : fais d'abord `shutdown`. |

**Suite : [lab 05](lab-05-avance-root-guard.md).**
