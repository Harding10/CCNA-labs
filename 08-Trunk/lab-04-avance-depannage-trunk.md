# Lab 04 — Dépanner un trunk

<div align="center">
  <img src="https://img.shields.io/badge/LAB-04-2563EB?style=for-the-badge" alt="Lab 04">
  <img src="https://img.shields.io/badge/NIVEAU-AVANC%C3%89-DC2626?style=for-the-badge" alt="Niveau avancé">
  <img src="https://img.shields.io/badge/DOMAINE-TRUNKING-7C3AED?style=for-the-badge" alt="Domaine trunking">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 01, trois pannes cassent la communication entre SW1 et SW2. Pour chacune : observer le symptôme, trouver la cause avec `show interfaces trunk`, corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes technicien d'astreinte alors que le trunk `e0/0` entre SW1 et SW2 connaît trois pannes successives : coupure totale inter-switches pour les VLAN 10 et 20, perte isolée du VLAN 20, puis nouveau blocage du VLAN 20 malgré une liste autorisée en apparence correcte.

Votre mission consiste à :

1. Repérer quelles paires de PC échouent pour chaque incident.
2. Comparer `show interfaces trunk` sur SW1 et SW2 (colonnes « allowed » et « active »).
3. Vérifier `show vlan brief` et l'état des ports avec `show interfaces status`.
4. Corriger chaque panne et confirmer la connectivité sur les VLAN 10 et 20.

## Topologie

Celle du [lab 01](lab-01-junior-trunk-802-1q.md) : SW1, SW2, PC-1 et PC-2 (VLAN 10), PC-3 et PC-4 (VLAN 20).

## Prérequis

Le lab 01 fonctionne : PC-1 pingue PC-2, PC-3 pingue PC-4. Applique **une panne à la fois**, puis remets l'état d'origine.

## Méthode

1. Quelles paires échouent : un seul VLAN, ou les deux ?
2. `show interfaces trunk` sur **les deux** switches.
3. Si le trunk est correct, `show vlan brief` sur chaque switch : le VLAN existe-t-il des deux côtés ?

---

## Panne 1

Sur SW2 :

```text
configure terminal
interface Ethernet0/0
 switchport mode access
end
```

**Symptôme.** Plus aucune communication entre SW1 et SW2, ni en VLAN 10 ni en VLAN 20. Les PC d'un même switch se pinguent encore.
**À trouver :** ce que `show interfaces trunk` affiche sur SW1 et sur SW2.

## Panne 2

Sur SW2 :

```text
configure terminal
interface Ethernet0/0
 switchport mode trunk
 switchport trunk allowed vlan 10
end
```

**Symptôme.** Le VLAN 10 passe, le VLAN 20 non.
**À trouver :** la liste des VLAN autorisés sur SW2 par rapport à SW1.

## Panne 3

Sur SW2 :

```text
configure terminal
interface Ethernet0/0
 switchport trunk allowed vlan 10,20
exit
no vlan 20
end
```

**Symptôme.** Même effet que la panne 2 pour le VLAN 20, alors que la liste des VLAN autorisés est correcte.
**À trouver :** la différence entre les colonnes « allowed » et « active » de `show interfaces trunk`, et l'état du port de PC-4.

---

## Solutions

### Panne 1

**Cause.** `e0/0` de SW2 est en mode `access` : SW1 envoie des trames étiquetées, que SW2 n'interprète pas comme un trunk.
**Preuve.** Sur SW2, `show interfaces trunk` ne liste pas `e0/0`. Sur SW1, le port est en trunk mais sans voisin cohérent.
**Correction.**

```text
configure terminal
interface Ethernet0/0
 switchport mode trunk
 switchport trunk allowed vlan 10,20
end
```

### Panne 2

**Cause.** La commande `switchport trunk allowed vlan 10` **remplace** la liste : le VLAN 20 n'est plus autorisé sur SW2.
**Preuve.** `show interfaces trunk` sur SW2 : « Vlans allowed on trunk » ne contient que `10`.
**Correction.**

```text
configure terminal
interface Ethernet0/0
 switchport trunk allowed vlan add 20
end
```

### Panne 3

**Cause.** Le VLAN 20 est autorisé sur le trunk mais n'existe plus sur SW2. Un VLAN n'est transporté que s'il est à la fois autorisé **et** actif.
**Preuve.** `show interfaces trunk` sur SW2 : « Vlans allowed on trunk » contient `10,20` mais « Vlans allowed and active in management domain » ne contient que `10`. `show interfaces status` : le port de PC-4 est `inactive`.
**Correction.**

```text
configure terminal
vlan 20
 name INVITES
end
```

## À retenir

Pour un trunk : mode des deux côtés, liste des VLAN autorisés des deux côtés, et existence du VLAN sur chaque switch. Dans cet ordre.
