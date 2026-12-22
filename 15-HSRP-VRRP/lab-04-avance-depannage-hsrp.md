# Lab 04 — Dépanner HSRP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-HSRP-VRRP-7C3AED?style=for-the-badge" alt="Domaine hsrp-vrrp">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 01, quatre pannes de redondance sont introduites une par une. Certaines se voient tout de suite, d'autres seulement quand le routeur actif tombe. Pour chacune : observer, trouver, corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes ingénieur réseau d'astreinte suite à un audit de résilience sur la passerelle redondante HSRP (`192.0.2.1`) partagée par R1 et R2 pour le LAN de PC-1. Quatre anomalies ont été signalées : rôles HSRP incohérents, alertes sur la console, absence de reprise du rôle nominal après remise en service, ou perte de connectivité lors du basculement.

Votre mission consiste à :

1. Reproduire chaque incident isolément sur la maquette opérationnelle du lab 01.
2. Contrôler les états, priorités et paramètres HSRP sur R1 et R2 avec `show standby brief`, `show standby` et les journaux console.
3. Exécuter un test de basculement réel afin de déceler les défauts invisibles en fonctionnement nominal.
4. Corriger chaque anomalie et prouver le bon fonctionnement de la redondance avant de passer à la suivante.

## Topologie

La maquette commune du [README](README.md), avec la configuration du [lab 01](lab-01-intermediaire-hsrp.md) : R1 `Active`, R2 `Standby`.

## Prérequis

Le lab 01 fonctionne. Applique **une panne à la fois**, puis remets l'état d'origine.

## Méthode

1. `show standby brief` sur R1 **et** R2 : états, priorités, adresse virtuelle.
2. Lis la console : HSRP signale les désaccords.
3. Teste le basculement : c'est le seul vrai test d'une redondance.

---

## Panne 1

Sur R2 :

```text
configure terminal
interface FastEthernet0/0
 no standby 1 ip 192.0.2.1
 no standby 1 priority 100
 no standby 1 preempt
 standby 2 ip 192.0.2.1
 standby 2 priority 100
 standby 2 preempt
end
```

**Symptôme.** Les deux routeurs affichent `Active`.
**À trouver :** pourquoi chacun se croit seul, et quel paramètre ne correspond pas.

## Panne 2

Sur R2 :

```text
configure terminal
interface FastEthernet0/0
 no standby 2 ip 192.0.2.1
 no standby 2 priority 100
 no standby 2 preempt
 standby 1 ip 192.0.2.254
 standby 1 priority 100
 standby 1 preempt
end
```

**Symptôme.** La console affiche un message de désaccord sur l'adresse virtuelle, et R2 ne prend pas le rôle `Standby` correctement.
**À trouver :** le message, et l'adresse virtuelle configurée sur chaque routeur.

## Panne 3

Sur R1 :

```text
configure terminal
interface FastEthernet0/0
 no standby 1 preempt
end
```

Puis : `shutdown`, 30 secondes d'attente, `no shutdown` sur `f0/0` de R1.

**Symptôme.** Quand R1 revient, il **ne reprend pas** le rôle actif : R2 reste `Active`, alors que R1 a une priorité plus haute.
**À trouver :** ce qui manque dans la configuration de R1.

## Panne 4

Sur PC-1 :

```text
PC-1> ip 192.0.2.10/24 192.0.2.2
```

**Symptôme.** Tout fonctionne : PC-1 joint `203.0.113.1`. Mais quand R1 tombe, PC-1 perd la sortie, alors que R2 a repris l'adresse virtuelle.
**À trouver :** la passerelle de PC-1, et pourquoi le basculement ne le sauve pas.

---

## Solutions

### Panne 1

**Cause.** R1 est dans le groupe 1, R2 dans le groupe 2. Deux groupes différents ne se voient pas : chaque routeur est seul dans son groupe, donc actif. Les deux annoncent la même adresse virtuelle avec deux MAC virtuelles différentes.
**Preuve.** `show standby brief` : groupe `1` sur R1, groupe `2` sur R2.
**Correction.**

```text
configure terminal
interface FastEthernet0/0
 no standby 2 ip 192.0.2.1
 no standby 2 priority 100
 no standby 2 preempt
 standby 1 ip 192.0.2.1
 standby 1 priority 100
 standby 1 preempt
end
```

### Panne 2

**Cause.** R1 annonce `192.0.2.1` et R2 `192.0.2.254` pour le même groupe. La console affiche un message du type `%HSRP-4-DIFFVIP1` indiquant que l'adresse virtuelle de l'actif est différente de celle configurée localement.
**Preuve.** `show standby` sur chaque routeur : `Virtual IP address` différente.
**Correction.**

```text
configure terminal
interface FastEthernet0/0
 no standby 1 ip 192.0.2.254
 standby 1 ip 192.0.2.1
end
```

### Panne 3

**Cause.** R1 n'a plus `preempt`. Sans lui, un routeur de priorité supérieure qui revient ne prend pas le rôle actif tant que l'actif en place fonctionne.
**Preuve.** `show standby brief` sur R1 : état `Standby`, sans le `P` de preempt, alors que sa priorité est `110`.
**Correction.**

```text
configure terminal
interface FastEthernet0/0
 standby 1 preempt
end
```

### Panne 4

**Cause.** PC-1 utilise l'adresse **réelle** de R1 (`192.0.2.2`) comme passerelle, et non l'adresse virtuelle. Tant que R1 fonctionne, tout marche ; quand R1 tombe, PC-1 continue d'envoyer vers une adresse qui ne répond plus.
**Preuve.** `show ip` sur PC-1 : passerelle `192.0.2.2`. Le test de bascule (shutdown de R1) échoue.
**Correction.** `PC-1> ip 192.0.2.10/24 192.0.2.1`

## À retenir

Une redondance n'est vérifiée que quand on la fait basculer. Teste toujours la panne du routeur actif.
