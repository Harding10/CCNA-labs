# Lab 03 — Négociation du trunk (DTP)

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-TRUNKING-7C3AED?style=for-the-badge" alt="Domaine trunking">
</div>

**Niveau : Intermédiaire**

## Objectif

Comprendre comment deux ports négocient automatiquement un trunk avec DTP, tester les combinaisons de modes, puis figer le trunk proprement.

## Topologie

Deux switches reliés par `Gi0/0`. Pas de PC nécessaire : on lit l'état du port.

```text
SW1 ──(Gi0/0)────(Gi0/0)── SW2
```

## Prérequis

[Lab 02](lab-02-intermediaire-vlan-autorises-natif.md).

## Configuration de départ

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
interface GigabitEthernet0/0
 switchport trunk encapsulation dot1q
 switchport mode dynamic desirable
 no shutdown
end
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
interface GigabitEthernet0/0
 switchport trunk encapsulation dot1q
 switchport mode dynamic auto
 no shutdown
end
```

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

## Les modes

| Mode | Comportement |
|---|---|
| `access` | Jamais de trunk |
| `trunk` | Toujours en trunk, et envoie des trames DTP |
| `dynamic auto` | Devient trunk si l'autre côté le propose |
| `dynamic desirable` | Propose le trunk et devient trunk si l'autre accepte |
| `trunk` + `nonegotiate` | Trunk fixe, sans aucun message DTP |

## Vérification

Après chaque changement, attends quelques secondes, puis lis sur SW1 et SW2 :

```text
show interfaces GigabitEthernet0/0 switchport
```

Relève `Administrative Mode`, `Operational Mode` et `Negotiation of Trunking`.

### Tableau à remplir

| SW1 | SW2 | Résultat attendu |
|---|---|---|
| `dynamic desirable` | `dynamic auto` | Trunk |
| `dynamic auto` | `dynamic auto` | **Pas de trunk** (access) : personne ne propose |
| `dynamic desirable` | `dynamic desirable` | Trunk |
| `trunk` | `dynamic auto` | Trunk |
| `trunk` | `access` | **Pas de trunk** : les deux extrémités ne sont pas d'accord |

Pour changer un mode : `interface GigabitEthernet0/0` puis `switchport mode <mode>`.

### Figer le trunk

La bonne pratique est de ne pas laisser un port négocier. Sur SW1 **et** SW2 :

```text
configure terminal
interface GigabitEthernet0/0
 switchport mode trunk
 switchport nonegotiate
end
```

`show interfaces GigabitEthernet0/0 switchport` affiche alors `Negotiation of Trunking: Off`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le port reste `access` | Les deux côtés sont-ils en `auto` ? Au moins un doit être `desirable` ou `trunk`. |
| `nonegotiate` est refusé | Le port doit être en mode `trunk` ou `access` d'abord, pas `dynamic`. |

**Suite : [lab 04](lab-04-avance-depannage-trunk.md).**
