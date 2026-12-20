# Lab 03 — Dépanner les VLAN

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-VLAN-7C3AED?style=for-the-badge" alt="Domaine vlan">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 01, trois pannes sont introduites une par une. Pour chacune : décrire le symptôme, trouver la cause, corriger, prouver. Les solutions sont à la fin.

## Topologie

Celle du [lab 01](lab-01-junior-creer-vlan.md) : SW1 et quatre PC, `192.0.2.10` à `.13`, VLAN 10 pour PC-A et PC-B, VLAN 20 pour PC-C et PC-D.

## Prérequis

Le lab 01 fonctionne : PC-A pingue PC-B, PC-C pingue PC-D. Applique **une panne à la fois**, puis remets l'état d'origine.

## Méthode

1. Qui ne joint pas qui ? Note les paires qui marchent et celles qui échouent.
2. `show vlan brief` : chaque port est-il dans le bon VLAN, et les VLAN existent-ils ?
3. `show interfaces status` : l'état de chaque port.
4. `show ip` sur les PC en cause.

---

## Panne 1

Sur SW1 :

```text
configure terminal
interface GigabitEthernet0/2
 switchport access vlan 20
end
```

**Symptôme.** PC-A ne pingue plus PC-B. En revanche, PC-B pingue PC-C.
**À trouver :** pourquoi PC-B joint PC-C mais plus PC-A, avec une seule commande sur SW1.

## Panne 2

Sur SW1 :

```text
configure terminal
no vlan 20
end
```

**Symptôme.** PC-C ne pingue plus PC-D. PC-A et PC-B fonctionnent toujours.
**À trouver :** l'état des ports `Gi0/3` et `Gi0/4` dans `show interfaces status`, et ce qui a changé dans `show vlan brief`.

## Panne 3

Sur PC-D :

```text
PC-D> ip 192.0.3.13/24
```

**Symptôme.** PC-D ne joint plus PC-C, alors que les deux sont dans le VLAN 20 et que les ports sont `connected`.
**À trouver :** ce qui, dans la configuration du PC et pas du switch, est faux.

---

## Solutions

### Panne 1

**Cause.** Le port `Gi0/2` de PC-B est passé dans le VLAN 20. PC-B se retrouve avec PC-C et PC-D, et sa demande ARP vers PC-A n'atteint plus le VLAN 10.
**Preuve.** `show vlan brief` place `Gi0/2` dans le VLAN 20.
**Correction.**

```text
configure terminal
interface GigabitEthernet0/2
 switchport access vlan 10
end
```

### Panne 2

**Cause.** Le VLAN 20 est supprimé, mais les ports `Gi0/3` et `Gi0/4` gardent la commande `switchport access vlan 20` : ils pointent vers un VLAN qui n'existe plus.
**Preuve.** `show interfaces status` : ces ports sont `inactive`. `show vlan brief` ne liste plus le VLAN 20.
**Correction.**

```text
configure terminal
vlan 20
 name INVITES
end
```

Les ports redeviennent `connected` d'eux-mêmes.

### Panne 3

**Cause.** PC-D est configuré en `192.0.3.13/24`, un autre réseau que PC-C (`192.0.2.12/24`). Sans passerelle, il ne peut pas envoyer de trafic hors de son réseau.
**Preuve.** `show ip` sur PC-D : adresse en `192.0.3.x`.
**Correction.** `PC-D> ip 192.0.2.13/24`

## À retenir

Un port `connected` ne garantit pas qu'il est dans le bon VLAN ni que le PC a la bonne adresse : le diagnostic va du câble, au VLAN, puis à la configuration du PC.
