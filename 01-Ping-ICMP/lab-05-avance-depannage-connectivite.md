# Lab 05 — Dépanner la connectivité de bout en bout

<div align="center">
  <img src="https://img.shields.io/badge/LAB-05-2563EB?style=for-the-badge" alt="Lab 05">
  <img src="https://img.shields.io/badge/NIVEAU-AVANC%C3%89-DC2626?style=for-the-badge" alt="Niveau avancé">
  <img src="https://img.shields.io/badge/TH%C3%88ME-D%C3%89PANNAGE%20IP-7C3AED?style=for-the-badge" alt="Dépannage IP">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 04, quatre pannes sont introduites une par une. Pour chacune : observer le symptôme, localiser la panne avec la méthode « du plus proche au plus loin », corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes administrateur réseau d'astreinte pour une entreprise reliant deux sites (`192.0.2.0/24` et `203.0.113.0/24`) à travers trois routeurs (`R1`, `R2` et `R3`). Quatre tickets d'incident distincts signalent des pertes totales de connectivité entre `PC-1` et `PC-3`, parfois malgré des interfaces apparemment actives.

Votre mission consiste à :

1. Traiter chaque incident isolément selon la méthode « du plus proche au plus loin ».
2. Localiser l'origine exacte du blocage à l'aide de `ping`, `trace`, `show ip`, `show ip interface brief` et `show ip route`.
3. Appliquer une correction unique et ciblée pour chaque panne.
4. Prouver le rétablissement de la connectivité de bout en bout entre `PC-1` et `PC-3`.

## Topologie

Celle du [lab 04](lab-04-intermediaire-ping-etendu-traceroute.md) : PC-1, R1, R2, R3, PC-3.

## Prérequis

Le lab 04 est terminé **avec** la route `10.0.12.0/30` ajoutée sur R3 : `ping` et `trace` de PC-1 vers `203.0.113.10` fonctionnent.

## Méthode

1. Depuis le PC : la passerelle répond-elle ?
2. `trace` vers la destination : où s'arrête-t-on, et comment (`*` ou message d'erreur) ?
3. Sur le dernier routeur vu : `show ip interface brief` et `show ip route`.
4. Corriger **une chose**, puis retester.

Applique **une panne à la fois**, puis remets la configuration d'origine avant la suivante.

---

## Panne 1

Sur PC-1 :

```text
PC-1> ip 192.0.2.10/24 192.0.2.254
```

**Symptôme.** `ping 192.0.2.1` répond, `ping 203.0.113.10` échoue.
**À trouver :** ce qui est faux, avec une seule commande sur PC-1.

## Panne 2

Sur R2 :

```text
configure terminal
interface GigabitEthernet1/0
 shutdown
end
```

**Symptôme.** `ping 203.0.113.10` échoue. `trace` affiche `192.0.2.1`, `10.0.12.2`, puis rien d'utile.
**À trouver :** quel routeur s'arrête, et sur quelle interface.

## Panne 3

Sur R3 :

```text
configure terminal
no ip route 192.0.2.0 255.255.255.0 10.0.23.1
end
```

**Symptôme.** `ping 203.0.113.10` échoue. `trace` affiche des `*` à partir de R3 : les paquets arrivent, mais les réponses ne reviennent pas.
**À trouver :** quel routeur n'a pas de route, vers quel réseau.

## Panne 4

Sur R3 :

```text
configure terminal
interface GigabitEthernet1/0
 ip address 203.0.113.1 255.255.255.0
end
```

**Explication :**

- `ip address 203.0.113.1 255.255.255.0` : rétablit le masque `/24` cohérent sur le LAN C afin que `R3` inclue bien l'ensemble du réseau `203.0.113.0/24`.

Sur PC-3, change aussi l'adresse : `ip 203.0.113.130/24 203.0.113.1`.

**Symptôme.** PC-3 n'est joignable depuis aucun autre équipement, même depuis R3, alors que toutes les interfaces sont `up up`.
**À trouver :** ce que `show ip route connected` sur R3 montre de faux.

---

## Solutions

### Panne 1

**Cause.** La passerelle de PC-1 est `192.0.2.254`, une adresse qui n'existe pas. PC-1 joint son réseau, mais ne sait pas envoyer le reste.
**Preuve.** `show ip` sur PC-1 affiche la mauvaise passerelle.
**Correction.** `ip 192.0.2.10/24 192.0.2.1`

### Panne 2

**Cause.** L'interface `g1/0` de R2 (vers R3) est arrêtée. R2 ne peut plus transmettre.
**Preuve.** `show ip interface brief` sur R2 : `GigabitEthernet1/0` est `administratively down`.
**Correction.**

```text
configure terminal
interface GigabitEthernet1/0
 no shutdown
end
```

### Panne 3

**Cause.** R3 reçoit les paquets de PC-1 mais n'a plus de route vers `192.0.2.0/24` pour répondre. Le trajet aller marche, le retour non.
**Preuve.** `show ip route` sur R3 : pas de ligne pour `192.0.2.0/24`.
**Correction.**

```text
configure terminal
ip route 192.0.2.0 255.255.255.0 10.0.23.1
end
```

**Explication :**

- `ip route 192.0.2.0 255.255.255.0 10.0.23.1` : restaure la route de retour sur `R3` vers le LAN A en passant par `R2` (`10.0.23.1`).

### Panne 4

**Cause.** Le masque `/25` de R3 réduit son réseau à `203.0.113.0` jusqu'à `203.0.113.127`. L'adresse `203.0.113.130` de PC-3 n'en fait plus partie : R3 ne la considère plus comme directement connectée.
**Preuve.** `show ip route connected` sur R3 affiche `203.0.113.0/25` au lieu de `/24`.
**Correction.**

```text
configure terminal
interface GigabitEthernet1/0
 ip address 203.0.113.1 255.255.255.0
end
```

Puis remets PC-3 à son adresse d'origine : `ip 203.0.113.10/24 203.0.113.1`.

## Retour à l'état de départ

Vérifie que `ping 203.0.113.10` et `trace` fonctionnent de nouveau depuis PC-1.

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Appliquer la méthode « du plus proche au plus loin » pour isoler une panne IP.
- [ ] Détecter une passerelle erronée sur un poste avec `show ip`.
- [ ] Repérer une interface arrêtée administrativement avec `show ip interface brief`.
- [ ] Identifier une route retour absente grâce à `trace` et `show ip route`.
- [ ] Diagnostiquer une incohérence de masque avec `show ip route connected`.
- [ ] Corriger chaque panne une par une et valider le retour du `ping` et du `trace` de `PC-1` vers `203.0.113.10`.

**Résultat attendu :** les quatre pannes ont été diagnostiquées, corrigées isolément et la connectivité de bout en bout est rétablie entre `PC-1` et `PC-3`.
