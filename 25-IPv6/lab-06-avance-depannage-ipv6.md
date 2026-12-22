# Lab 06 — Dépanner IPv6

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 03, trois pannes IPv6 sont introduites une par une. Pour chacune : observer, trouver la couche en cause, corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes technicien support réseau niveau 2 et trois tickets d'incident IPv6 successifs sont ouverts sur l'interconnexion R1–R2 reliant PC-1 et PC-2. À chaque intervention, la connectivité inter-sites est interrompue alors que la topologie physique reste intacte.

Votre mission consiste à :

1. Isoler chaque incident en testant d'abord la passerelle locale, puis le chemin avec `trace`.
2. Inspecter l'état IPv6, la table de routage et le voisinage NDP sur l'équipement où le trafic s'interrompt.
3. Identifier la cause précise de chaque panne et justifier votre diagnostic par une sortie `show`.
4. Appliquer la correction adaptée et prouver le rétablissement complet de la connectivité IPv6.

## Topologie

La maquette commune du [README](README.md), avec la configuration du [lab 03](lab-03-intermediaire-routage-statique-ipv6.md) : PC-1, R1, R2, PC-2, routes statiques dans les deux sens.

## Prérequis

Le lab 03 fonctionne : PC-1 pingue PC-2. Applique **une panne à la fois**, puis remets l'état d'origine.

## Méthode

1. `ping` de la passerelle : le PC joint-il son routeur ? (Couche locale.)
2. `trace` vers la destination : où ça s'arrête ?
3. Sur le routeur où ça s'arrête : `show ipv6 interface brief`, `show ipv6 route`, `show ipv6 neighbors`.

---

## Panne 1

Sur R1 :

```text
configure terminal
no ipv6 unicast-routing
end
```

**Symptôme.** PC-1 joint toujours R1 (`2001:db8:10:1::1`), mais plus PC-2. Les routes statiques sont toujours dans la configuration.
**À trouver :** ce que `show running-config | include unicast` montre, et pourquoi R1 ne transmet plus.

## Panne 2

Sur R2 :

```text
configure terminal
interface GigabitEthernet1/0
 no ipv6 address 2001:db8:10:2::1/64
 ipv6 address 2001:db8:10:3::1/64
end
```

**Symptôme.** PC-1 n'atteint plus PC-2. `trace` va jusqu'à R2 puis s'arrête. PC-2 ne joint pas sa passerelle.
**À trouver :** la différence entre le préfixe configuré sur R2 et celui des PC, avec `show ipv6 interface brief` sur R2.

## Panne 3

Sur R1 :

```text
configure terminal
no ipv6 route 2001:db8:10:2::/64 2001:db8:12::2
ipv6 route 2001:db8:10:2::/64 2001:db8:12::3
end
```

**Symptôme.** PC-1 joint R1 mais pas PC-2. La route existe bien dans `show ipv6 route`.
**À trouver :** ce que `show ipv6 neighbors` affiche pour le prochain saut `2001:DB8:12::3`.

---

## Solutions

### Panne 1

**Cause.** Sans `ipv6 unicast-routing`, R1 ne route plus : il joint et répond sur ses propres adresses, mais ne transmet rien d'une interface à l'autre. Il n'envoie plus non plus d'annonces de routeur.
**Preuve.** `show running-config | include ipv6 unicast-routing` : aucune ligne. `show ipv6 interface FastEthernet0/0` ne mentionne plus d'annonces de routeur envoyées.
**Correction.**

```text
configure terminal
ipv6 unicast-routing
end
```

### Panne 2

**Cause.** R2 porte maintenant `2001:db8:10:3::/64` sur son LAN, alors que PC-2 est en `2001:db8:10:2::10/64`. R2 n'a donc plus de réseau `…:10:2::/64` connecté : il ne peut ni être la passerelle de PC-2 (`…:10:2::1` n'existe plus), ni lui livrer les paquets de PC-1.
**Preuve.** `show ipv6 interface brief` sur R2 : `g1/0` en `2001:DB8:10:3::1`. `show ipv6 route` sur R2 : pas de ligne `C 2001:DB8:10:2::/64`.
**Correction.**

```text
configure terminal
interface GigabitEthernet1/0
 no ipv6 address 2001:db8:10:3::1/64
 ipv6 address 2001:db8:10:2::1/64
end
```

### Panne 3

**Cause.** Le prochain saut `2001:db8:12::3` est dans le réseau de la liaison, donc la route est installée. Mais personne n'a cette adresse : R1 envoie une sollicitation de voisin (NDP) à laquelle personne ne répond.
**Preuve.** `show ipv6 neighbors` sur R1 : `2001:DB8:12::3` en état `INCMP` (incomplet), comme une entrée ARP `Incomplete` en IPv4.
**Correction.**

```text
configure terminal
no ipv6 route 2001:db8:10:2::/64 2001:db8:12::3
ipv6 route 2001:db8:10:2::/64 2001:db8:12::2
end
```

## À retenir

Les pannes IPv6 suivent la même méthode qu'en IPv4. Les trois nouveautés à penser : `ipv6 unicast-routing`, NDP à la place d'ARP (`show ipv6 neighbors`), et l'adresse locale au lien comme prochain saut.
