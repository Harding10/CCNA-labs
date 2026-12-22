# Lab 04 — Sens et placement d'une ACL

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ACL-7C3AED?style=for-the-badge" alt="Domaine acl">
</div>

**Niveau : Intermédiaire**

## Objectif

Comprendre `in` et `out`, et voir par l'expérience pourquoi une ACL standard se place près de la destination, et pourquoi une ACL de sortie ne filtre pas le trafic que le routeur génère lui-même.

## Scénario professionnel

Vous êtes technicien réseau junior et votre responsable vous confie une maquette de test sur le routeur R1 reliant LAN A (`192.0.2.0/24`) et LAN B (`198.51.100.0/24`).

Avant de valider la mise en production de nouvelles politiques de filtrage, votre équipe souhaite documenter concrètement l'effet du sens d'application (`in` ou `out`), du refus implicite et du traitement des paquets générés localement par le routeur.

Votre mission consiste à :

1. Tester une ACL standard filtrant PC-2 (`192.0.2.11`) en entrée (`f0/0 in`) puis en sortie (`g1/0 out`) et comparer les résultats.
2. Observer l'impact du refus implicite lorsqu'une ACL ne comporte aucune règle `permit`.
3. Vérifier qu'une ACL appliquée en sortie ne bloque pas les paquets émis directement par R1.
4. Nettoyer chaque ACL entre les tests afin de valider chaque comportement isolément.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[Lab 01](lab-01-junior-acl-standard.md). Pars de la configuration du lab 01 **sans** l'ACL sur R1 : retire-la avec `no access-list 10` et `interface GigabitEthernet1/0` puis `no ip access-group 10 out`.

## Les sens

| Sens | Quand l'ACL est lue |
|---|---|
| `in` | Quand un paquet **arrive** sur l'interface, avant le routage |
| `out` | Quand un paquet **sort** par l'interface, après le routage |

## Expérience 1 — ACL standard près de la source

Sur R1 :

```text
configure terminal
access-list 10 deny host 192.0.2.11
access-list 10 permit any
interface FastEthernet0/0
 ip access-group 10 in
end
```

**Explication :**

- `ip access-group 10 in` : applique l'ACL standard dès l'arrivée des paquets sur `FastEthernet0/0` (avant le routage), ce qui bloque aussi le trafic de PC-2 destiné à R1 lui-même.

Teste depuis PC-2 :

1. `PC-2> ping 198.51.100.10 -c 2` : échec (attendu).
2. `PC-2> ping 192.0.2.1 -c 2` : **échec aussi**. L'ACL est lue dès l'arrivée sur `f0/0`, et elle refuse **tout** paquet venant de PC-2, même à destination de R1.
3. `PC-1> ping 198.51.100.10 -c 2` : succès.

**Conclusion :** une ACL standard ne connaît que la source : près de la source, elle coupe PC-2 de tout, pas seulement du réseau B.

Retire-la :

```text
configure terminal
interface FastEthernet0/0
 no ip access-group 10 in
end
```

## Expérience 2 — La même ACL près de la destination

Sur R1 :

```text
configure terminal
interface GigabitEthernet1/0
 ip access-group 10 out
end
```

**Explication :**

- `ip access-group 10 out` : applique la même ACL après la décision de routage, à la sortie vers LAN B, afin de préserver l'accès de PC-2 à sa passerelle.

1. `PC-2> ping 198.51.100.10 -c 2` : échec (attendu).
2. `PC-2> ping 192.0.2.1 -c 2` : **succès** cette fois. PC-2 est coupé du réseau B seulement.

Retire-la : `interface GigabitEthernet1/0` puis `no ip access-group 10 out`.

## Expérience 3 — Le refus implicite

Sur R1 :

```text
configure terminal
access-list 20 deny host 192.0.2.11
interface GigabitEthernet1/0
 ip access-group 20 out
end
```

**Explication :**

- L'absence de `permit any` laisse agir le refus implicite en fin d'ACL, qui rejette même le trafic de PC-1.

Cette ACL n'a **aucun** `permit`. `PC-1> ping 198.51.100.10 -c 2` : échec. `show access-lists 20` : seule la règle de PC-2 existe, mais le refus implicite a pris tout le reste.

Retire-la : `no ip access-group 20 out` puis `no access-list 20`.

## Expérience 4 — Une ACL `out` ne filtre pas le trafic du routeur

Sur R1 :

```text
configure terminal
access-list 30 deny any
interface GigabitEthernet1/0
 ip access-group 30 out
end
```

**Explication :**

- `access-list 30 deny any` : bloque tout le trafic **transitant** vers LAN B en sortie de `GigabitEthernet1/0`, mais ne filtre pas les paquets générés localement par R1.

1. `PC-1> ping 198.51.100.10 -c 2` : échec. L'ACL bloque tout ce qui traverse R1 vers le réseau B.
2. Sur R1 : `ping 198.51.100.10` : **succès**. Les paquets que R1 génère lui-même ne sont jamais filtrés par une ACL de sortie.

Retire-la : `no ip access-group 30 out` puis `no access-list 30`.

## À retenir

| ACL | Où la poser | Pourquoi |
|---|---|---|
| Standard (source seulement) | Près de la **destination** | Sinon elle bloque trop |
| Étendue (source, destination, port) | Près de la **source** | Pour ne pas faire traverser le réseau à du trafic refusé |

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le comportement ne change pas | `show ip interface <interface> | include access list` : l'ACL est-elle sur la bonne interface, dans le bon sens ? |
| Un test donne un résultat inattendu | Une ancienne ACL est encore appliquée : retire-les une par une. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Distinguer l'effet de `in` (avant routage) et `out` (après routage) sur une ACL standard.
- [ ] Constater que `access-list 10` en `in` sur `f0/0` coupe PC-2 de sa passerelle, alors qu'en `out` sur `g1/0` elle ne le coupe que de LAN B.
- [ ] Mettre en évidence le refus implicite avec une ACL sans règle `permit`.
- [ ] Vérifier qu'une ACL `deny any` en `out` bloque PC-1 mais laisse passer un ping émis directement depuis R1.
- [ ] Retirer proprement chaque association `ip access-group` et chaque ACL entre les tests.

**Résultat attendu :** vous maîtrisez l'impact du sens (`in`/`out`), du placement, du refus implicite et du trafic auto-généré par le routeur.

**Suite : [lab 05](lab-05-avance-depannage-acl.md).**
