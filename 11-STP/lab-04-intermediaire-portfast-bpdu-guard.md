# Lab 04 — PortFast et BPDU Guard

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STP-7C3AED?style=for-the-badge" alt="Domaine stp">
</div>

**Niveau : Intermédiaire**

## Objectif

Accélérer la mise en service des ports de PC avec PortFast, et protéger le réseau avec BPDU Guard : un switch branché par erreur sur un port de PC doit être coupé automatiquement.

## Scénario professionnel

Vous êtes administrateur réseau dans un open space où les postes mettent trop longtemps à obtenir le réseau au démarrage. De plus, un switch non autorisé (SW4) a été branché par erreur sur une prise murale. Sur SW1, vous devez accélérer et sécuriser les ports utilisateurs `e0/2-3` du VLAN 10 avec PortFast et BPDU Guard.

Votre mission consiste à :

1. Activer `portfast` et `bpduguard enable` sur `e0/2-3` de SW1.
2. Comparer la reprise du ping entre PC-2 et PC-1 avec puis sans PortFast sur `e0/2`.
3. Brancher SW4 sur `e0/3` et vérifier le blocage `err-disabled` (`bpduguard`).
4. Retirer SW4 et réactiver le port manuellement (ou via `errdisable recovery`).

## Topologie

```text
PC-1 ──(e0/2)── SW1 ──(e0/3)── SW4  (switch « intrus »)
                  │
               (e0/0)
                  │
                 PC-2
```

Détail : PC-1 sur `SW1 e0/2`, PC-2 sur `SW1 e0/0`, SW4 relié plus tard à `SW1 e0/3`.

| Équipement | Adresse |
|---|---|
| PC-1 | `192.0.2.10/24` |
| PC-2 | `192.0.2.11/24` |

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
interface Ethernet0/0
 description PC-2
 switchport mode access
 switchport access vlan 10
 no shutdown
exit
interface range Ethernet0/2 - 3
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
PC-1> ip 192.0.2.10/24
PC-2> ip 192.0.2.11/24
```

## Vérification

### Partie 1 — PortFast

1. Sur SW1 : `show spanning-tree interface Ethernet0/2 portfast` : `Portfast is enabled`.
2. Lance `PC-2> ping 192.0.2.10 -t`. Sur SW1, `e0/2` : `shutdown` puis `no shutdown`. Le ping reprend presque tout de suite.
3. Retire PortFast : `interface Ethernet0/2` puis `no spanning-tree portfast`. Refais le `shutdown` / `no shutdown` : le port passe par les états d'écoute et d'apprentissage, et le ping reste coupé plusieurs secondes (jusqu'à environ 30 s avec le STP classique).
4. Remets `spanning-tree portfast`.

### Partie 2 — BPDU Guard

1. Branche SW4 sur `SW1 e0/3`.
2. SW4 émet des BPDU. Sur la console de SW1, un message apparaît : `%SPANTREE-2-BLOCK_BPDUGUARD`, puis le port passe en `err-disabled`.
3. Sur SW1 : `show interfaces status err-disabled` : `e0/3` est listé, avec la cause `bpduguard`.
4. `PC-1` et `PC-2` ne sont pas affectés.

### Récupérer le port

1. Débranche SW4.
2. Sur SW1 : `interface Ethernet0/3` puis `shutdown` et `no shutdown`.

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
| Le port de SW4 n'est pas coupé | `show spanning-tree interface Ethernet0/3 detail` : `Bpdu guard is enabled` apparaît-il ? |
| Le port reste `err-disabled` | Un simple `no shutdown` ne suffit pas : fais d'abord `shutdown`. |

**Suite : [lab 05](lab-05-avance-root-guard.md).**
