# Lab 04 — Dépanner le NAT

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-NAT-PAT-7C3AED?style=for-the-badge" alt="Domaine nat-pat">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 03 (PAT), quatre pannes empêchent les PC de sortir. Pour chacune : observer, trouver, corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes ingénieur support réseau et intervenez sur quatre tickets d'incident affectant la sortie Internet des postes `10.0.10.0/24` (PC-1, PC-2 et PC-3) vers le serveur SRV (`198.51.100.10`) à travers le routeur NAT/PAT R1. Selon les cas, aucun poste ne parvient à sortir malgré une passerelle joignable, ou bien un seul poste accède au serveur externe à la fois.

Votre mission consiste à :

1. Reproduire chaque incident isolément sur la maquette opérationnelle du lab 03 après avoir purgé la table NAT.
2. Isoler la couche en cause en testant d'abord la passerelle `10.0.10.1`, puis la connectivité depuis R1 vers `198.51.100.10`.
3. Inspecter `show ip nat statistics`, `show ip nat translations`, les ACL et la table de routage pour identifier la cause exacte.
4. Appliquer la correction adaptée et prouver que les trois PC accèdent simultanément à `198.51.100.10`.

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
interface FastEthernet0/0
 no ip nat inside
 ip nat outside
exit
interface GigabitEthernet1/0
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
no ip nat inside source list 1 interface GigabitEthernet1/0 overload
ip nat inside source list 1 interface GigabitEthernet1/0
end
```

Puis : `clear ip nat translation *`, `PC-1> ping 198.51.100.10`, **puis** `PC-2> ping 198.51.100.10`.

**Symptôme.** PC-1 sort, PC-2 ne sort pas, tant que la traduction de PC-1 existe.
**À trouver :** ce qui manque sur la commande de traduction.

---

## Solutions

### Panne 1

**Cause.** Les rôles `inside` et `outside` sont inversés : R1 traduit dans le mauvais sens, donc ne traduit rien.
**Preuve.** `show ip nat statistics` : `Outside interfaces: FastEthernet0/0`, `Inside interfaces: GigabitEthernet1/0`.
**Correction.**

```text
configure terminal
interface FastEthernet0/0
 no ip nat outside
 ip nat inside
exit
interface GigabitEthernet1/0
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

**Cause.** Sans `overload`, la traduction associe **une** adresse privée à l'adresse publique de l'interface. Quand PC-1 l'occupe, PC-2 ne peut pas être traduit.
**Preuve.** `show ip nat translations` : une seule entrée pour PC-1. `show running-config | include ip nat inside source` : pas de `overload`.
**Correction.**

```text
configure terminal
no ip nat inside source list 1 interface GigabitEthernet1/0
ip nat inside source list 1 interface GigabitEthernet1/0 overload
end
clear ip nat translation *
```

## À retenir

Dans cet ordre : le routage (la route existe), les rôles `inside` et `outside`, la liste d'accès (qui est traduit), la commande de traduction (comment).
