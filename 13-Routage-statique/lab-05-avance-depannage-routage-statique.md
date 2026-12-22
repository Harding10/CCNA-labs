# Lab 05 — Dépanner le routage statique

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STATIC-ROUTING-7C3AED?style=for-the-badge" alt="Domaine static-routing">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 02, quatre pannes de routage statique sont introduites une par une. Pour chacune : observer le symptôme, trouver la route en cause, corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes ingénieur support réseau et plusieurs tickets d'incident distincts vous sont remontés concernant la communication entre PC-1 (`192.0.2.0/24`) et le LAN C (`203.0.113.0/24`, hébergeant PC-3 et PC-4) via R1, R2 et R3. Selon les tickets, tout le LAN C devient inaccessible ou seul l'un des deux postes distants ne répond plus.

Votre mission consiste à :

1. Appliquer et reproduire chaque incident isolément sur la maquette opérationnelle.
2. Localiser le dernier routeur atteint à l'aide de `trace` depuis PC-1.
3. Comparer `show ip route <destination>` et la configuration active sur le routeur suspecté.
4. Identifier la cause, appliquer la correction et vérifier la connectivité avant de passer au ticket suivant.

## Topologie

La maquette du [lab 02](lab-02-junior-routes-statiques-3-routeurs.md) : PC-1, R1, R2, R3, avec PC-3 (`203.0.113.10`) et PC-4 (`203.0.113.200`) sur le LAN C.

## Prérequis

Le lab 02 fonctionne : PC-1 pingue PC-3 et PC-4. Applique **une panne à la fois**, puis remets l'état d'origine.

## Méthode

1. `trace` depuis PC-1 vers la destination : où ça s'arrête ?
2. `show ip route <destination>` sur le dernier routeur vu : quelle route le routeur choisit-il vraiment ?
3. Compare `show running-config | include ip route` et `show ip route static` : une route écrite mais absente de la table est un indice.

---

## Panne 1

Sur R1 :

```text
configure terminal
no ip route 203.0.113.0 255.255.255.0 10.0.12.2
ip route 203.0.113.0 255.255.255.0 10.0.12.5
end
```

**Symptôme.** PC-1 n'atteint plus le LAN C. `trace` ne dépasse pas `192.0.2.1`.
**À trouver :** pourquoi `show ip route static` sur R1 n'affiche plus cette route alors qu'elle est dans la configuration.

## Panne 2

Sur R3 :

```text
configure terminal
no ip route 192.0.2.0 255.255.255.0 10.0.23.1
end
```

**Symptôme.** PC-1 n'atteint plus PC-3. `trace` affiche `192.0.2.1`, `10.0.12.2`, `10.0.23.2`, puis des `*`.
**À trouver :** quel routeur reçoit les paquets mais ne peut pas répondre.

## Panne 3

Sur R1 :

```text
configure terminal
no ip route 203.0.113.0 255.255.255.0 10.0.12.2
ip route 203.0.113.0 255.255.255.128 10.0.12.2
end
```

**Symptôme.** PC-1 joint PC-3 (`203.0.113.10`) mais pas PC-4 (`203.0.113.200`).
**À trouver :** quelles adresses la route couvre-t-elle, et laquelle manque ?

## Panne 4

Sur R2 :

```text
configure terminal
ip route 203.0.113.0 255.255.255.128 Null0
end
```

**Symptôme.** PC-1 joint PC-4 (`203.0.113.200`) mais pas PC-3 (`203.0.113.10`). `trace` vers PC-3 s'arrête sur R2.
**À trouver :** la commande qui montre quelle route R2 applique réellement à `203.0.113.10`.

---

## Solutions

### Panne 1

**Cause.** Le prochain saut `10.0.12.5` n'est pas dans le réseau `10.0.12.0/30` de R1 : R1 ne sait pas comment l'atteindre. IOS n'installe pas une route dont le prochain saut est injoignable.
**Preuve.** `show ip route static` ne liste pas la route ; `show running-config | include ip route` l'affiche.
**Correction.**

```text
configure terminal
no ip route 203.0.113.0 255.255.255.0 10.0.12.5
ip route 203.0.113.0 255.255.255.0 10.0.12.2
end
```

**Explication :**

- `no ip route ... 10.0.12.5` : supprime la route pointant vers un prochain saut hors du sous-réseau `10.0.12.0/30`.
- `ip route ... 10.0.12.2` : rétablit R2 comme prochain saut joignable pour installer la route dans la table.

### Panne 2

**Cause.** Les paquets de PC-1 arrivent jusqu'à R3 et PC-3 répond, mais R3 n'a plus de route vers `192.0.2.0/24` : sa réponse est perdue.
**Preuve.** `show ip route 192.0.2.10` sur R3 : `% Network not in table`.
**Correction.**

```text
configure terminal
ip route 192.0.2.0 255.255.255.0 10.0.23.1
end
```

### Panne 3

**Cause.** La route a un masque `/25` : elle ne couvre que `203.0.113.0` à `203.0.113.127`. PC-4, en `.200`, est en dehors.
**Preuve.** `show ip route 203.0.113.200` sur R1 : `% Network not in table`. `show ip route 203.0.113.10` donne la route.
**Correction.**

```text
configure terminal
no ip route 203.0.113.0 255.255.255.128 10.0.12.2
ip route 203.0.113.0 255.255.255.0 10.0.12.2
end
```

**Explication :**

- `255.255.255.0` (`/24`) : remplace le masque trop restrictif `/25` afin de couvrir aussi bien PC-3 (`.10`) que PC-4 (`.200`).

### Panne 4

**Cause.** R2 a deux routes qui correspondent à `203.0.113.10` : la route correcte `203.0.113.0/24` et la route `/25` vers `Null0`. La plus précise gagne : tout le trafic vers la moitié basse du LAN C est jeté.
**Preuve.** `show ip route 203.0.113.10` sur R2 : `203.0.113.0/25 ... Null0`. `show ip route 203.0.113.200` : la route `/24` vers R3.
**Correction.**

```text
configure terminal
no ip route 203.0.113.0 255.255.255.128 Null0
end
```

**Explication :**

- `no ip route ... 255.255.255.128 Null0` : retire la route `/25` plus précise qui détournait le trafic vers `Null0` pour la moitié basse du LAN C.

## À retenir

Les pannes de routage statique se trouvent avec `show ip route <adresse>` : il montre la route **réellement choisie**, pas celle qu'on croit avoir écrite.

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Diagnostiquer et corriger la panne 1 en comparant `show running-config | include ip route` et `show ip route static`.
- [ ] Localiser la panne 2 à l'aide de `trace` depuis PC-1 et de `show ip route 192.0.2.10` sur le routeur concerné.
- [ ] Identifier l'erreur de masque de la panne 3 en testant `show ip route 203.0.113.10` et `show ip route 203.0.113.200` sur R1.
- [ ] Détecter le conflit de préfixe le plus long de la panne 4 avec `show ip route 203.0.113.10` sur R2 et restaurer la joignabilité de PC-3 et PC-4.

**Résultat attendu :** être capable de diagnostiquer méthodiquement et de corriger quatre classes courantes d'incidents de routage statique.
