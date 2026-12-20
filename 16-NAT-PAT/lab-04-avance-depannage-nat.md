# Lab 04 — Dépanner le NAT

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-NAT-PAT-7C3AED?style=for-the-badge" alt="Domaine nat-pat">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 03 (PAT), quatre pannes empêchent les PC de sortir. Pour chacune : observer, trouver, corriger, prouver. Les solutions sont à la fin.

## Topologie

La maquette commune du [README](README.md) avec la configuration du [lab 03](lab-03-intermediaire-pat.md).

## Prérequis

Le lab 03 fonctionne : les trois PC pinguent `198.51.100.10`. Applique **une panne à la fois**, puis remets l'état d'origine. Après chaque panne, fais `clear ip nat translation *` sur R1 avant de tester.

## Méthode

1. Depuis un PC : la passerelle `10.0.10.1` répond-elle ? (Si non, ce n'est pas du NAT.)
2. Depuis R1 : `ping 198.51.100.10` répond-il ? (Si non, c'est du routage.)
3. `show ip nat statistics` : les interfaces `inside` / `outside`, les traductions, les `Misses`.
4. `show ip nat translations` pendant un ping : y a-t-il une entrée ?

---

## Panne 1

Sur R1 :

```text
configure terminal
interface GigabitEthernet0/0
 no ip nat inside
 ip nat outside
exit
interface GigabitEthernet0/1
 no ip nat outside
 ip nat inside
end
```

**Symptôme.** Les PC joignent R1 mais pas le serveur. `show ip nat translations` reste vide.
**À trouver :** ce que `show ip nat statistics` indique pour chaque interface.

## Panne 2

Sur R1 :

```text
configure terminal
no access-list 1
access-list 1 permit 10.0.20.0 0.0.0.255
end
```

**Symptôme.** Les PC n'atteignent plus le serveur, le routage est correct, aucune traduction n'apparaît.
**À trouver :** la ligne de `show access-lists` qui explique pourquoi `10.0.10.0/24` n'est pas traduit.

## Panne 3

Sur R1 :

```text
configure terminal
no ip route 0.0.0.0 0.0.0.0 203.0.113.1
end
```

**Symptôme.** Aucun PC ne joint le serveur. `ping 198.51.100.10` depuis R1 échoue aussi.
**À trouver :** ce que R1 sait faire d'un paquet pour `198.51.100.10`, avec une commande `show ip route`.

## Panne 4

Sur R1 :

```text
configure terminal
no ip nat inside source list 1 interface GigabitEthernet0/1 overload
ip nat inside source list 1 interface GigabitEthernet0/1
end
```

Puis : `clear ip nat translation *`, `PC-A> ping 198.51.100.10`, **puis** `PC-B> ping 198.51.100.10`.

**Symptôme.** PC-A sort, PC-B ne sort pas, tant que la traduction de PC-A existe.
**À trouver :** ce qui manque sur la commande de traduction.

---

## Solutions

### Panne 1

**Cause.** Les rôles `inside` et `outside` sont inversés : R1 traduit dans le mauvais sens, donc ne traduit rien.
**Preuve.** `show ip nat statistics` : `Outside interfaces: GigabitEthernet0/0`, `Inside interfaces: GigabitEthernet0/1`.
**Correction.**

```text
configure terminal
interface GigabitEthernet0/0
 no ip nat outside
 ip nat inside
exit
interface GigabitEthernet0/1
 no ip nat inside
 ip nat outside
end
```

### Panne 2

**Cause.** `access-list 1` autorise `10.0.20.0/24`, un réseau qui n'existe pas ici. Les paquets de `10.0.10.0/24` ne correspondent à aucune ligne : ils ne sont pas traduits, puis rejetés par R2.
**Preuve.** `show access-lists` : une seule ligne, `permit 10.0.20.0, wildcard bits 0.0.0.255`, sans aucun `match`.
**Correction.**

```text
configure terminal
no access-list 1
access-list 1 permit 10.0.10.0 0.0.0.255
end
```

### Panne 3

**Cause.** R1 n'a plus de route vers l'extérieur : `198.51.100.10` est inconnu. Le NAT n'intervient qu'après le routage, donc rien n'est traduit.
**Preuve.** `show ip route 198.51.100.10` : `% Network not in table`.
**Correction.**

```text
configure terminal
ip route 0.0.0.0 0.0.0.0 203.0.113.1
end
```

### Panne 4

**Cause.** Sans `overload`, la traduction associe **une** adresse privée à l'adresse publique de l'interface. Quand PC-A l'occupe, PC-B ne peut pas être traduit.
**Preuve.** `show ip nat translations` : une seule entrée pour PC-A. `show running-config | include ip nat inside source` : pas de `overload`.
**Correction.**

```text
configure terminal
no ip nat inside source list 1 interface GigabitEthernet0/1
ip nat inside source list 1 interface GigabitEthernet0/1 overload
end
clear ip nat translation *
```

## À retenir

Dans cet ordre : le routage (la route existe), les rôles `inside` et `outside`, la liste d'accès (qui est traduit), la commande de traduction (comment).
