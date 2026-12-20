# Lab 02 — NAT dynamique avec un pool

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-NAT-PAT-7C3AED?style=for-the-badge" alt="Domaine nat-pat">
</div>

**Niveau : Intermédiaire**

## Objectif

Traduire automatiquement les PC privés avec une adresse prise dans un pool d'adresses publiques, et constater ce qui se passe quand le pool est épuisé.

## Topologie

La maquette commune du [README](README.md) : PC-A, PC-B, PC-C, SW1, R1, R2, SRV.

Le pool contient **deux** adresses publiques : `203.0.113.20` et `203.0.113.21`. Il y a trois PC.

## Prérequis

[Lab 01](lab-01-junior-nat-statique.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range GigabitEthernet0/0 - 3
 switchport mode access
 no shutdown
exit
interface range GigabitEthernet0/1 - 3
 spanning-tree portfast
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 description INSIDE
 ip address 10.0.10.1 255.255.255.0
 ip nat inside
 no shutdown
exit
interface GigabitEthernet0/1
 description OUTSIDE
 ip address 203.0.113.2 255.255.255.0
 ip nat outside
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 203.0.113.1
access-list 1 permit 10.0.10.0 0.0.0.255
ip nat pool PUBLIC 203.0.113.20 203.0.113.21 netmask 255.255.255.0
ip nat inside source list 1 pool PUBLIC
end
write memory
```

`access-list 1` désigne **qui** a le droit d'être traduit (le réseau privé). `ip nat pool` définit les adresses publiques disponibles. `ip nat inside source list 1 pool PUBLIC` relie les deux.

### R2

```text
enable
configure terminal
hostname R2
interface GigabitEthernet0/0
 ip address 203.0.113.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet0/1
 ip address 198.51.100.1 255.255.255.0
 no shutdown
end
write memory
```

### PC et serveur

```text
PC-A> ip 10.0.10.10/24 10.0.10.1
PC-B> ip 10.0.10.11/24 10.0.10.1
PC-C> ip 10.0.10.12/24 10.0.10.1
SRV> ip 198.51.100.10/24 198.51.100.1
```

## Vérification

1. `PC-A> ping 198.51.100.10 -c 2` : succès. Sur R1 : `show ip nat translations` : `10.0.10.10` est traduit en `203.0.113.20`.
2. `PC-B> ping 198.51.100.10 -c 2` : succès. `10.0.10.11` reçoit `203.0.113.21`.
3. `PC-C> ping 198.51.100.10 -c 2` : **échec**. Le pool est vide : deux adresses, déjà prises par PC-A et PC-B.
4. Sur R1 : `show ip nat statistics`. `Misses` augmente : des paquets n'ont trouvé aucune traduction. La ligne du pool indique `allocated 2` et `misses` pour les demandes refusées.
5. Libère le pool : `clear ip nat translation *`. Refais `PC-C> ping 198.51.100.10 -c 2` : succès, il prend la première adresse libre.

## À retenir

Le NAT dynamique associe **une adresse publique par hôte actif** : avec un pool de deux, trois hôtes ne peuvent pas sortir en même temps. Une traduction libère son adresse après un délai d'inactivité (24 heures par défaut pour les traductions simples).

C'est la limite que le PAT résout au lab suivant.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Aucun PC n'est traduit | `access-list 1` couvre-t-elle `10.0.10.0/24` ? `show access-lists`. |
| Le troisième PC passe | L'entrée d'un des deux premiers a peut-être expiré : `show ip nat translations`. |

**Suite : [lab 03](lab-03-intermediaire-pat.md).**
