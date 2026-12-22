# Lab 06 — Dépanner STP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STP-7C3AED?style=for-the-badge" alt="Domaine stp">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 02, trois pannes liées à Spanning Tree sont introduites une par une. Pour chacune : observer, trouver la cause, corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes ingénieur réseau sur le triangle SW1–SW2–SW3, où SW1 est racine du VLAN 10 et SW2 racine du VLAN 20. Trois tickets surviennent : la racine du VLAN 10 a changé ; PC-1 attend trente secondes après chaque rebranchement ; le lien SW3–SW1 tombe en basculant le trafic par SW2.

Votre mission consiste à :

1. Vérifier les racines et le port bloqué avec `show spanning-tree summary`, `root` et `vlan 10`.
2. Observer l'état transitoire de `e0/2` sur SW1 après réactivation.
3. Contrôler les ports bloqués avec `show interfaces status err-disabled` sur SW3.
4. Corriger chaque panne et confirmer le retour à l'état nominal.

## Topologie

La maquette commune du [README](README.md), avec la configuration du [lab 02](lab-02-intermediaire-root-bridge.md) : SW1 racine du VLAN 10, SW2 racine du VLAN 20.

## Prérequis

Le lab 02 fonctionne : `show spanning-tree summary` montre SW1 et SW2 comme racines de leurs VLAN. Applique **une panne à la fois**, puis remets l'état d'origine.

## Méthode

1. `show spanning-tree summary` et `show spanning-tree root` : qui est root, pour quel VLAN ?
2. `show spanning-tree vlan 10` : quel port est bloqué, et est-ce le bon ?
3. `show interfaces status err-disabled` : un port a-t-il été coupé par une protection ?

---

## Panne 1

Sur SW3 :

```text
configure terminal
spanning-tree vlan 10 priority 0
end
```

**Symptôme.** Tout fonctionne, mais SW1 n'est plus la racine du VLAN 10 et le port bloqué a changé de lien.
**À trouver :** le nouveau root, et pourquoi ce n'est pas anodin (il n'est pas au centre du réseau).

## Panne 2

Sur SW1 :

```text
configure terminal
interface Ethernet0/2
 no spanning-tree portfast
end
```

Puis sur SW1 : `interface Ethernet0/2`, `shutdown`, `no shutdown`.

**Symptôme.** Après chaque rebranchement, PC-1 met environ trente secondes avant de pouvoir joindre le réseau.
**À trouver :** l'état du port `e0/2` juste après `no shutdown`.

## Panne 3

Sur SW3 :

```text
configure terminal
interface Ethernet0/0
 spanning-tree bpduguard enable
end
```

Puis, pour déclencher la protection : sur SW3, `interface Ethernet0/0`, `shutdown`, `no shutdown`.

**Symptôme.** Le lien SW3–SW1 tombe et ne revient pas. Le trafic passe désormais par SW2, et le port bloqué ailleurs est devenu actif.
**À trouver :** l'état de `e0/0` sur SW3, et pourquoi une protection pour les PC coupe un lien entre switches.

---

## Solutions

### Panne 1

**Cause.** SW3 a une priorité de 0 pour le VLAN 10 : il devient racine. Le trafic du VLAN 10 est maintenant organisé autour d'un switch d'accès, ce qui allonge les chemins et peut saturer ses liens.
**Preuve.** `show spanning-tree vlan 10` sur n'importe quel switch : le `Root ID` porte la priorité `10` et l'adresse de SW3. `show spanning-tree root` le confirme.
**Correction.**

```text
configure terminal
no spanning-tree vlan 10 priority
end
```

SW1 (priorité 4096) redevient racine. Pour que cela ne se reproduise pas, on active Root Guard sur les liens vers les switches d'accès (lab 05).

### Panne 2

**Cause.** Sans PortFast, un port qui monte passe par les états d'écoute et d'apprentissage avant de transmettre (environ 30 secondes en STP classique).
**Preuve.** `show spanning-tree interface Ethernet0/2` juste après `no shutdown` : le port est en `LIS` puis `LRN`, pas encore `FWD`.
**Correction.**

```text
configure terminal
interface Ethernet0/2
 spanning-tree portfast
end
```

### Panne 3

**Cause.** BPDU Guard est conçu pour les ports des PC, qui ne doivent jamais recevoir de BPDU. Sur un lien entre switches, les BPDU sont normaux : la protection coupe le port (`err-disabled`) au premier BPDU reçu.
**Preuve.** `show interfaces status err-disabled` sur SW3 : `e0/0` avec la cause `bpduguard`. Le message `%SPANTREE-2-BLOCK_BPDUGUARD` apparaît sur la console.
**Correction.**

```text
configure terminal
interface Ethernet0/0
 no spanning-tree bpduguard enable
 shutdown
 no shutdown
end
```

## À retenir

Les protections STP ont chacune leur place : BPDU Guard sur les ports utilisateur, Root Guard vers les switches d'accès, jamais BPDU Guard sur un lien entre switches.
