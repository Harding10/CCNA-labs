# Lab 05 — Dépanner OSPF

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-OSPF-7C3AED?style=for-the-badge" alt="Domaine ospf">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 02, quatre pannes OSPF sont introduites une par une. Pour chacune : observer le symptôme, trouver si le problème est un **voisinage** ou une **annonce**, corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes ingénieur réseau de niveau 2 et intervenez sur quatre incidents successifs affectant le domaine OSPF entre R1 (`1.1.1.1`), R2 (`2.2.2.2`) et R3 (`3.3.3.3`). Selon les signalements reçus, les relations de voisinage tombent ou disparaissent, ou bien le réseau `203.0.113.0/24` derrière R3 n'est plus propagé vers R1 et R2.

Votre mission consiste à :

1. Reproduire chaque incident isolément sur la maquette fonctionnelle du lab 02.
2. Vérifier l'état des voisinages avec `show ip ospf neighbor`.
3. Diagnostiquer si l'anomalie relève de la formation du voisinage ou de l'annonce des réseaux à l'aide des commandes `show ip ospf interface` et `show ip protocols`.
4. Corriger la configuration, valider le rétablissement complet et passer au ticket suivant.

## Topologie

La maquette commune du [README](README.md) avec la configuration du [lab 02](lab-02-intermediaire-router-id-passive.md) : R1, R2, R3 en chaîne, router-ids `1.1.1.1`, `2.2.2.2`, `3.3.3.3`.

## Prérequis

Le lab 02 fonctionne : `show ip ospf neighbor` montre les voisins en `FULL`, et `ping 203.0.113.1 source Loopback0` depuis R1 réussit. Applique **une panne à la fois**, puis remets l'état d'origine.

## Méthode

1. `show ip ospf neighbor` : le voisin est-il présent, et en quel état ?
2. Si le voisin manque : `show ip ospf interface <interface>` des deux côtés (zone, minuteurs, type de réseau, passive).
3. Si le voisin est `FULL` mais qu'une route manque : `show ip ospf interface brief` sur le routeur d'origine : le réseau est-il dans OSPF ?

---

## Panne 1

Sur R3 :

```text
configure terminal
router ospf 1
 no network 10.0.23.0 0.0.0.3 area 0
 network 10.0.23.0 0.0.0.3 area 1
end
```

**Symptôme.** R2 et R3 ne sont plus voisins. R1 ne voit plus `203.0.113.0/24`.
**À trouver :** la ligne de `show ip ospf interface FastEthernet0/0` qui diffère entre R2 et R3, et le message de la console.

## Panne 2

Sur R1 :

```text
configure terminal
interface FastEthernet0/0
 ip ospf hello-interval 5
end
```

**Symptôme.** R1 perd son voisin R2 après un délai, et ne le retrouve pas.
**À trouver :** les minuteurs `Hello` et `Dead` de R1 comparés à ceux de R2, sur `f0/0`.

## Panne 3

Sur R2 :

```text
configure terminal
router ospf 1
 passive-interface GigabitEthernet1/0
end
```

**Symptôme.** R2 perd R3, et R1 perd `203.0.113.0/24`. R1 et R2 restent voisins.
**À trouver :** la commande qui liste les interfaces passives de R2.

## Panne 4

Sur R3 :

```text
configure terminal
router ospf 1
 no network 203.0.113.0 0.0.0.255 area 0
end
```

**Symptôme.** Les trois routeurs restent voisins en `FULL`, mais R1 et R2 n'ont plus la route `203.0.113.0/24`.
**À trouver :** pourquoi les voisinages sont sains alors qu'une route manque, et la commande qui le montre sur R3.

---

## Solutions

### Panne 1

**Cause.** R3 place la liaison dans la zone 1, alors que R2 est dans la zone 0 : les deux routeurs doivent être dans la même zone sur un lien pour devenir voisins.
**Preuve.** `show ip ospf interface FastEthernet0/0` : `Area 1` sur R3, `Area 0` sur R2. La console de R2 affiche `%OSPF-4-ERRRCV: Received invalid packet: mismatch area ID`.
**Correction.**

```text
configure terminal
router ospf 1
 no network 10.0.23.0 0.0.0.3 area 1
 network 10.0.23.0 0.0.0.3 area 0
end
```

### Panne 2

**Cause.** Un hello de 5 secondes (et donc un dead de 20) ne correspond pas au 10 / 40 de R2. Deux routeurs ne forment un voisinage que si ces minuteurs sont identiques.
**Preuve.** `show ip ospf interface FastEthernet0/0` sur R1 : `Hello 5, Dead 20` ; sur R2 : `Hello 10, Dead 40`.
**Correction.**

```text
configure terminal
interface FastEthernet0/0
 no ip ospf hello-interval
end
```

### Panne 3

**Cause.** `g1/0` de R2 est passive : OSPF n'y envoie plus de Hello, donc plus de voisin R3. Les réseaux de R3 disparaissent.
**Preuve.** `show ip protocols` sur R2 : `g1/0` dans la liste des interfaces passives.
**Correction.**

```text
configure terminal
router ospf 1
 no passive-interface GigabitEthernet1/0
end
```

### Panne 4

**Cause.** La loopback de R3 n'est plus couverte par une commande `network` : OSPF ne l'annonce plus. Le voisinage n'a rien à voir avec les réseaux annoncés.
**Preuve.** `show ip ospf interface brief` sur R3 : `Lo0` a disparu de la liste.
**Correction.**

```text
configure terminal
router ospf 1
 network 203.0.113.0 0.0.0.255 area 0
end
```

## À retenir

Un voisinage manquant se règle sur l'interface (zone, minuteurs, passive). Une route manquante avec un voisinage sain se règle dans les commandes `network` du routeur d'origine.
