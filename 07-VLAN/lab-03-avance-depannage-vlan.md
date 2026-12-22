# Lab 03 — Dépanner les VLAN

<div align="center">
  <img src="https://img.shields.io/badge/LAB-03-2563EB?style=for-the-badge" alt="Lab 03">
  <img src="https://img.shields.io/badge/NIVEAU-AVANC%C3%89-DC2626?style=for-the-badge" alt="Niveau avancé">
  <img src="https://img.shields.io/badge/DOMAINE-VLAN-7C3AED?style=for-the-badge" alt="Domaine vlan">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 01, trois pannes sont introduites une par une. Pour chacune : décrire le symptôme, trouver la cause, corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes technicien support après une maintenance sur SW1. Trois tickets s'enchaînent : PC-1 ne joint plus PC-2 alors que PC-2 joint PC-3 ; PC-3 et PC-4 ne communiquent plus tandis que le VLAN 10 fonctionne ; enfin PC-4 ne joint plus PC-3 malgré des ports `connected`.

Votre mission consiste à :

1. Relever quelles paires de PC communiquent ou échouent pour chaque incident.
2. Vérifier les VLAN, l'état des ports sur SW1 et l'adressage IP des PC.
3. Identifier la cause exacte de chaque panne et appliquer le correctif.
4. Prouver le rétablissement des pings dans les VLAN 10 et 20.

## Topologie

Celle du [lab 01](lab-01-junior-creer-vlan.md) : SW1 et quatre PC, `192.0.2.10` à `.13`, VLAN 10 pour PC-1 et PC-2, VLAN 20 pour PC-3 et PC-4.

## Prérequis

Le lab 01 fonctionne : PC-1 pingue PC-2, PC-3 pingue PC-4. Applique **une panne à la fois**, puis remets l'état d'origine.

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
interface Ethernet0/2
 switchport access vlan 20
end
```

**Symptôme.** PC-1 ne pingue plus PC-2. En revanche, PC-2 pingue PC-3.
**À trouver :** pourquoi PC-2 joint PC-3 mais plus PC-1, avec une seule commande sur SW1.

## Panne 2

Sur SW1 :

```text
configure terminal
no vlan 20
end
```

**Symptôme.** PC-3 ne pingue plus PC-4. PC-1 et PC-2 fonctionnent toujours.
**À trouver :** l'état des ports `e0/3` et `e0/4` dans `show interfaces status`, et ce qui a changé dans `show vlan brief`.

## Panne 3

Sur PC-4 :

```text
PC-4> ip 192.0.3.13/24
```

**Symptôme.** PC-4 ne joint plus PC-3, alors que les deux sont dans le VLAN 20 et que les ports sont `connected`.
**À trouver :** ce qui, dans la configuration du PC et pas du switch, est faux.

---

## Solutions

### Panne 1

**Cause.** Le port `e0/2` de PC-2 est passé dans le VLAN 20. PC-2 se retrouve avec PC-3 et PC-4, et sa demande ARP vers PC-1 n'atteint plus le VLAN 10.
**Preuve.** `show vlan brief` place `e0/2` dans le VLAN 20.
**Correction.**

```text
configure terminal
interface Ethernet0/2
 switchport access vlan 10
end
```

**Explication :**

- `interface Ethernet0/2` : cible le port de PC-2 affecté par erreur au VLAN 20.
- `switchport access vlan 10` : replace PC-2 dans le même VLAN que PC-1.

### Panne 2

**Cause.** Le VLAN 20 est supprimé, mais les ports `e0/3` et `e0/4` gardent la commande `switchport access vlan 20` : ils pointent vers un VLAN qui n'existe plus.
**Preuve.** `show interfaces status` : ces ports sont `inactive`. `show vlan brief` ne liste plus le VLAN 20.
**Correction.**

```text
configure terminal
vlan 20
 name INVITES
end
```

**Explication :**

- `vlan 20` / `name INVITES` : recrée le VLAN supprimé afin de réactiver automatiquement les ports `Ethernet0/3` et `Ethernet0/4` restés `inactive`.

Les ports redeviennent `connected` d'eux-mêmes.

### Panne 3

**Cause.** PC-4 est configuré en `192.0.3.13/24`, un autre réseau que PC-3 (`192.0.2.12/24`). Sans passerelle, il ne peut pas envoyer de trafic hors de son réseau.
**Preuve.** `show ip` sur PC-4 : adresse en `192.0.3.x`.
**Correction.** `PC-4> ip 192.0.2.13/24`

## À retenir

Un port `connected` ne garantit pas qu'il est dans le bon VLAN ni que le PC a la bonne adresse : le diagnostic va du câble, au VLAN, puis à la configuration du PC.

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Diagnostiquer une mauvaise affectation de VLAN avec `show vlan brief`.
- [ ] Repérer des ports `inactive` liés à un VLAN supprimé via `show interfaces status`.
- [ ] Identifier une erreur de sous-réseau IP côté poste avec `show ip`.
- [ ] Corriger successivement les trois pannes et rétablir les pings PC-1↔PC-2 et PC-3↔PC-4.

**Résultat attendu :** les trois incidents VLAN et adressage sont diagnostiqués avec preuves, corrigés et validés sur SW1 et les quatre PC.
