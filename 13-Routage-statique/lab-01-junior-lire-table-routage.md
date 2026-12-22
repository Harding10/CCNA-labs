# Lab 01 — Lire une table de routage

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STATIC-ROUTING-7C3AED?style=for-the-badge" alt="Domaine static-routing">
</div>

**Niveau : Junior**

## Objectif

Savoir lire `show ip route` : les codes `C`, `L` et `S`, les nombres entre crochets, et la règle qui choisit la route la plus précise.

## Scénario professionnel

Vous êtes technicien réseau junior chargé d'interconnecter deux réseaux distants représentés par `192.0.2.0/24` sur R1 et `203.0.113.0/24` sur R2, reliés via `10.0.12.0/30`. Avant d'intervenir sur des routeurs de production, votre responsable vous confie l'analyse détaillée de la table de routage et la vérification des règles de sélection de routes sur IOS.

Votre mission consiste à :

1. Identifier les routes connectées (`C`) et locales (`L`) créées automatiquement sur R1.
2. Configurer une route statique vers `203.0.113.0/24`, puis la route retour sur R2, et tester le ping depuis `Loopback0`.
3. Interpréter le code `S`, la distance administrative et la métrique affichés par `show ip route`.
4. Vérifier la règle du préfixe le plus long en ajoutant une route `203.0.0.0/16` vers `Null0`.

## Topologie

Deux routeurs. Les réseaux derrière chaque routeur sont représentés par des loopbacks.

```text
R1 (Loopback0) ──(f0/0)────(f0/0)── R2 (Loopback0)
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Loopback0 | `192.0.2.1/24` (réseau A) |
| R1 | f0/0 | `10.0.12.1/30` |
| R2 | f0/0 | `10.0.12.2/30` |
| R2 | Loopback0 | `203.0.113.1/24` (réseau B) |

## Prérequis

[IPv4, lab 03](../04-IPv4-Subnetting/lab-03-intermediaire-vlsm.md).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface Loopback0
 ip address 192.0.2.1 255.255.255.0
exit
interface FastEthernet0/0
 ip address 10.0.12.1 255.255.255.252
 no shutdown
end
write memory
```

**Explication :**

- `interface Loopback0` : crée une interface virtuelle toujours active simulant le réseau LAN A (`192.0.2.0/24`).
- `ip address 10.0.12.1 255.255.255.252` : adresse le lien point à point `/30` vers R2.

### R2

```text
enable
configure terminal
hostname R2
interface Loopback0
 ip address 203.0.113.1 255.255.255.0
exit
interface FastEthernet0/0
 ip address 10.0.12.2 255.255.255.252
 no shutdown
end
write memory
```

## Manipulation

### Partie 1 — Les routes que le routeur crée seul

Sur R1 : `show ip route`.

| Code | Sens | Exemple |
|---|---|---|
| `C` | Réseau directement connecté | `192.0.2.0/24` via `Loopback0` |
| `L` | Adresse locale du routeur lui-même (toujours `/32`) | `192.0.2.1/32` |

Fais aussi `show ip route connected` et `show ip route local` pour séparer les deux types. R1 ne connaît pas `203.0.113.0/24` : il n'est pas connecté.

### Partie 2 — Ajouter une route statique

Sur R1 :

```text
configure terminal
ip route 203.0.113.0 255.255.255.0 10.0.12.2
end
```

**Explication :**

- `ip route 203.0.113.0 255.255.255.0 10.0.12.2` : ajoute une route statique vers le réseau `203.0.113.0/24` en désignant R2 (`10.0.12.2`) comme prochain saut.

`show ip route` affiche maintenant :

```text
S    203.0.113.0/24 [1/0] via 10.0.12.2
```

`S` = route statique. `[1/0]` = **distance administrative** 1 (la fiabilité de la source, 0 pour une route connectée, 1 pour une statique) et **métrique** 0.

Teste : `ping 203.0.113.1` **réussit** : R1 utilise comme source l'adresse de sa sortie, `10.0.12.1`, et R2 connaît ce réseau (il est connecté). Teste ensuite `ping 203.0.113.1 source Loopback0` : il **échoue**, car la source est `192.0.2.1` et R2 n'a pas de route vers `192.0.2.0/24` pour répondre.

Sur R2 :

```text
configure terminal
ip route 192.0.2.0 255.255.255.0 10.0.12.1
end
```

Reteste `ping 203.0.113.1 source Loopback0` : il répond.

### Partie 3 — La route la plus précise gagne

Sur R1 :

```text
configure terminal
ip route 203.0.0.0 255.255.0.0 Null0
end
```

**Explication :**

- `203.0.0.0 255.255.0.0` : préfixe englobant `/16`, volontairement moins précis que la route `/24` existante.
- `Null0` : interface virtuelle poubelle qui détruit les paquets dirigés vers elle.

Cette route englobe tout `203.0.0.0/16` et envoie le trafic dans le vide (`Null0`).

1. `show ip route 203.0.113.1` : R1 utilise **`203.0.113.0/24`** (via `10.0.12.2`), plus précis que le `/16`.
2. `show ip route 203.5.5.5` : R1 utilise **`203.0.0.0/16`** vers `Null0`, seule route qui correspond.
3. `ping 203.0.113.1` fonctionne toujours.

## Vérification

- Peux-tu dire, en lisant une ligne de `show ip route`, de quel type est la route, vers quel réseau, par quel voisin ?
- `show ip route 203.0.113.1` te dit quelle route le routeur choisirait **réellement** pour cette destination.

## À retenir

Le routeur choisit toujours la route dont le préfixe est le plus long (le plus précis) qui correspond à la destination. La distance administrative ne départage que deux routes de **même** préfixe venues de sources différentes.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| La route `S` n'apparaît pas | Le prochain saut est-il joignable ? `ping 10.0.12.2`. Une route dont le prochain saut est hors des réseaux connectés n'est pas installée. |
| `ping ... source Loopback0` échoue | Il manque la route de retour vers l'adresse source sur le routeur d'en face, comme dans le lab Ping, lab 04. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Distinguer les routes connectées (`C`) et locales (`L` en `/32`) via `show ip route`, `show ip route connected` et `show ip route local`.
- [ ] Interpréter la ligne `S 203.0.113.0/24 [1/0] via 10.0.12.2` (code, préfixe, distance administrative, métrique, prochain saut).
- [ ] Expliquer la différence de résultat entre `ping 203.0.113.1` et `ping 203.0.113.1 source Loopback0` avant l'ajout de la route retour sur R2.
- [ ] Démontrer la règle du préfixe le plus long en comparant `show ip route 203.0.113.1` et `show ip route 203.5.5.5` après ajout de la route `/16` vers `Null0`.

**Résultat attendu :** être capable de lire une table de routage Cisco IOS et d'expliquer quelle route sera effectivement sélectionnée pour une destination donnée.

**Suite : [lab 02](lab-02-junior-routes-statiques-3-routeurs.md).**
