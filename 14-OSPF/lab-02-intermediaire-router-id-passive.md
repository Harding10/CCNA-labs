# Lab 02 — Router-ID et interfaces passives

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-OSPF-7C3AED?style=for-the-badge" alt="Domaine ospf">
</div>

**Niveau : Intermédiaire**

## Objectif

Fixer le router-id de chaque routeur, empêcher OSPF d'envoyer des messages sur les interfaces où il n'y a pas de voisin (`passive-interface`), et suivre une route sur trois routeurs.

## Scénario professionnel

Vous êtes administrateur réseau d'une entreprise reliant trois routeurs en chaîne — R1 (`192.0.2.0/24`), R2 (`198.51.100.0/24`) et R3 (`203.0.113.0/24`) — via les liaisons `10.0.12.0/30` et `10.0.23.0/30`. Afin de stabiliser l'identification des équipements et d'éviter la diffusion inutile de messages Hello vers les réseaux d'extrémité, vous devez durcir le déploiement OSPF.

Votre mission consiste à :

1. Attribuer manuellement un `router-id` fixe (`1.1.1.1`, `2.2.2.2`, `3.3.3.3`) sur R1, R2 et R3.
2. Configurer `passive-interface default` et ne réactiver OSPF que sur les interfaces d'interconnexion.
3. Vérifier les voisinages `FULL`, les routes OSPF apprises et la connectivité de bout en bout entre R1 et R3.
4. Tester la modification du `router-id` de R1 et constater l'effet de `clear ip ospf process`.

## Topologie

La maquette commune du [README](README.md) : R1, R2, R3 en chaîne.

## Prérequis

[Lab 01](lab-01-junior-ospf-deux-routeurs.md).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface Loopback0
 ip address 192.0.2.1 255.255.255.0
 ip ospf network point-to-point
exit
interface FastEthernet0/0
 ip address 10.0.12.1 255.255.255.252
 no shutdown
exit
router ospf 1
 router-id 1.1.1.1
 passive-interface default
 no passive-interface FastEthernet0/0
 network 10.0.12.0 0.0.0.3 area 0
 network 192.0.2.0 0.0.0.255 area 0
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
interface Loopback0
 ip address 198.51.100.1 255.255.255.0
 ip ospf network point-to-point
exit
interface FastEthernet0/0
 ip address 10.0.12.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet1/0
 ip address 10.0.23.1 255.255.255.252
 no shutdown
exit
router ospf 1
 router-id 2.2.2.2
 passive-interface default
 no passive-interface FastEthernet0/0
 no passive-interface GigabitEthernet1/0
 network 10.0.12.0 0.0.0.3 area 0
 network 10.0.23.0 0.0.0.3 area 0
 network 198.51.100.0 0.0.0.255 area 0
end
write memory
```

### R3

```text
enable
configure terminal
hostname R3
interface Loopback0
 ip address 203.0.113.1 255.255.255.0
 ip ospf network point-to-point
exit
interface FastEthernet0/0
 ip address 10.0.23.2 255.255.255.252
 no shutdown
exit
router ospf 1
 router-id 3.3.3.3
 passive-interface default
 no passive-interface FastEthernet0/0
 network 10.0.23.0 0.0.0.3 area 0
 network 203.0.113.0 0.0.0.255 area 0
end
write memory
```

`passive-interface default` rend toutes les interfaces passives, puis on réactive seulement celles qui ont un voisin OSPF.

## Vérification

1. Sur R2 : `show ip ospf neighbor`. Deux voisins : `1.1.1.1` et `3.3.3.3`, état `FULL`.
2. Sur R1 : `show ip route ospf`. Trois routes : `198.51.100.0/24`, `10.0.23.0/30` et `203.0.113.0/24`, la dernière avec un coût plus élevé (`[110/3]`) car elle est à deux sauts.
3. Sur R1 : `ping 203.0.113.1 source Loopback0`. Succès de bout en bout.
4. Sur R1 : `show ip protocols`. La liste des interfaces passives contient `Loopback0`. Le réseau `192.0.2.0/24` est quand même annoncé : **passive** veut dire « n'envoie pas de Hello », pas « n'annonce pas ».
5. Sur R1 : `show ip ospf interface brief`. Les deux interfaces sont dans l'`Area 0`.

### Changer un router-id

Sur R1 :

```text
configure terminal
router ospf 1
 router-id 11.11.11.11
end
```

IOS affiche un message : il faut recharger OSPF pour appliquer le changement. Fais `clear ip ospf process` (réponds `yes`). Après quelques secondes, `show ip ospf neighbor` sur R2 montre le voisin `11.11.11.11`. Remets `router-id 1.1.1.1` puis `clear ip ospf process`.

## À retenir

- Fixe toujours le router-id à la main : il ne change plus quand tu ajoutes une loopback.
- Les interfaces vers les utilisateurs doivent être passives : elles annoncent leur réseau sans envoyer de messages OSPF à des PC.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Un voisin n'apparaît pas | L'interface de liaison a-t-elle `no passive-interface` ? `show ip protocols`. |
| Une route manque chez les autres | `show ip ospf interface brief` sur le routeur d'origine : le LAN est-il dans OSPF ? |

**Suite : [lab 03](lab-03-intermediaire-election-dr-bdr.md).**
