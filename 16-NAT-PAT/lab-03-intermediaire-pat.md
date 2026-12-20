# Lab 03 — PAT : une adresse publique pour tous

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-NAT-PAT-7C3AED?style=for-the-badge" alt="Domaine nat-pat">
</div>

**Niveau : Intermédiaire**

## Objectif

Faire sortir tous les PC privés avec **une seule** adresse publique, celle de l'interface de sortie de R1. C'est le cas de presque toutes les connexions Internet de maison et d'entreprise.

## Topologie

La maquette commune du [README](README.md) : PC-A, PC-B, PC-C, SW1, R1, R2, SRV.

## Prérequis

[Lab 02](lab-02-intermediaire-nat-dynamique.md).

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
ip nat inside source list 1 interface GigabitEthernet0/1 overload
end
write memory
```

Le mot **`overload`** active le PAT : plusieurs hôtes partagent la même adresse publique, distingués par leur numéro de port.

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

1. `PC-A`, `PC-B` et `PC-C` : `ping 198.51.100.10 -c 2`. **Tous réussissent**, en même temps.
2. Sur R1 : `show ip nat translations`. Trois lignes `icmp` : l'adresse publique est **toujours** `203.0.113.2`, avec un identifiant différent pour chaque PC, face à trois `Inside local` différents.
3. Sur R1 : `show ip nat statistics`. Le nombre total de traductions et la ligne `interface GigabitEthernet0/1 overload`.
4. Sur R1 : `debug ip nat` puis un ping depuis PC-A : tu vois `NAT*: s=10.0.10.10->203.0.113.2` à l'aller et `NAT*: s=198.51.100.10, d=203.0.113.2->10.0.10.10` au retour. Arrête avec `undebug all`.
5. `SRV> ping 203.0.113.2 -c 2` : R1 répond (c'est sa propre adresse), mais SRV ne peut atteindre aucun PC privé : le PAT n'ouvre que le sens sortant.

## À retenir

| Type | Adresses publiques | Traduction |
|---|---|---|
| Statique | une par hôte, fixe | dans les deux sens |
| Dynamique | pool, une par hôte actif | sortant |
| PAT (`overload`) | une seule pour tous | sortant, distingué par les ports |

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Aucune traduction | `show ip nat statistics` : les interfaces `inside` et `outside` sont-elles bien déclarées ? `access-list 1` est-elle correcte ? |
| Un seul PC marche | La ligne contient-elle bien `overload` ? |

**Suite : [lab 04](lab-04-avance-depannage-nat.md).**
