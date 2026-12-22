# Lab 03 — PAT : une adresse publique pour tous

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-NAT-PAT-7C3AED?style=for-the-badge" alt="Domaine nat-pat">
</div>

**Niveau : Intermédiaire**

## Objectif

Faire sortir tous les PC privés avec **une seule** adresse publique, celle de l'interface de sortie de R1. C'est le cas de presque toutes les connexions Internet de maison et d'entreprise.

## Scénario professionnel

Vous êtes administrateur réseau et devez donner un accès simultané au serveur externe SRV (`198.51.100.10`) aux trois postes du LAN privé `10.0.10.0/24` (PC-1, PC-2 et PC-3). Ne disposant que de l'unique adresse publique affectée à l'interface `GigabitEthernet1/0` de R1 (`203.0.113.2`), vous devez déployer la traduction d'adresses et de ports (PAT).

Votre mission consiste à :

1. Configurer l'`access-list 1` et activer le PAT avec le mot-clé `overload` sur `GigabitEthernet1/0` de R1.
2. Vérifier que PC-1, PC-2 et PC-3 joignent simultanément `198.51.100.10` avec la même adresse publique.
3. Contrôler les traductions et statistiques avec `show ip nat translations`, `show ip nat statistics` et `debug ip nat`.
4. Vérifier depuis SRV que le PAT n'autorise pas les connexions entrantes initiées vers les postes privés.

## Topologie

La maquette commune du [README](README.md) : PC-1, PC-2, PC-3, SW1, R1, R2, SRV.

## Prérequis

[Lab 02](lab-02-intermediaire-nat-dynamique.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range Ethernet0/0 - 3
 switchport mode access
 no shutdown
exit
interface range Ethernet0/1 - 3
 spanning-tree portfast
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 description INSIDE
 ip address 10.0.10.1 255.255.255.0
 ip nat inside
 no shutdown
exit
interface GigabitEthernet1/0
 description OUTSIDE
 ip address 203.0.113.2 255.255.255.0
 ip nat outside
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 203.0.113.1
access-list 1 permit 10.0.10.0 0.0.0.255
ip nat inside source list 1 interface GigabitEthernet1/0 overload
end
write memory
```

Le mot **`overload`** active le PAT : plusieurs hôtes partagent la même adresse publique, distingués par leur numéro de port.

### R2

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 ip address 203.0.113.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet1/0
 ip address 198.51.100.1 255.255.255.0
 no shutdown
end
write memory
```

### PC et serveur

```text
PC-1> ip 10.0.10.10/24 10.0.10.1
PC-2> ip 10.0.10.11/24 10.0.10.1
PC-3> ip 10.0.10.12/24 10.0.10.1
SRV> ip 198.51.100.10/24 198.51.100.1
```

## Vérification

1. `PC-1`, `PC-2` et `PC-3` : `ping 198.51.100.10 -c 2`. **Tous réussissent**, en même temps.
2. Sur R1 : `show ip nat translations`. Trois lignes `icmp` : l'adresse publique est **toujours** `203.0.113.2`, avec un identifiant différent pour chaque PC, face à trois `Inside local` différents.
3. Sur R1 : `show ip nat statistics`. Le nombre total de traductions et la ligne `interface GigabitEthernet1/0 overload`.
4. Sur R1 : `debug ip nat` puis un ping depuis PC-1 : tu vois `NAT*: s=10.0.10.10->203.0.113.2` à l'aller et `NAT*: s=198.51.100.10, d=203.0.113.2->10.0.10.10` au retour. Arrête avec `undebug all`.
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
