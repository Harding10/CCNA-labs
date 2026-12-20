# Lab 02 — Un routeur client DNS

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-DNS-7C3AED?style=for-the-badge" alt="Domaine dns">
</div>

**Niveau : Junior**

## Objectif

Configurer R2 pour utiliser le serveur DNS de R1, comprendre `ip domain-name`, lire `show hosts`, et savoir pourquoi un routeur « gèle » quand on se trompe de commande.

## Topologie

```text
R1 ──(Gi0/0)── SW1 ──(Gi0/1)── SRV
                 │
              (Gi0/2)
                 │
                R2 (Gi0/0)
```

Détail : `SW1 Gi0/0` vers `R1 Gi0/0`, `SW1 Gi0/1` vers SRV, `SW1 Gi0/2` vers `R2 Gi0/0`.

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `192.0.2.1/24` (serveur DNS) |
| R2 | Gi0/0 | `192.0.2.2/24` (client DNS) |
| SRV | e0 | `192.0.2.10/24` |

## Prérequis

[Lab 01](lab-01-junior-serveur-dns-routeur.md) : R1, SW1 et SRV gardent leur configuration.

## Configuration

### SW1 (même base qu'au lab 01)

```text
enable
configure terminal
hostname SW1
interface range GigabitEthernet0/0 - 2
 switchport mode access
 no shutdown
exit
interface GigabitEthernet0/1
 spanning-tree portfast
end
write memory
```

### R1 (inchangé)

```text
enable
configure terminal
hostname R1
ip domain-name lab.test
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
ip dns server
ip host srv.lab.test 192.0.2.10
ip host www.lab.test 192.0.2.10
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
ip domain-name lab.test
ip name-server 192.0.2.1
ip domain-lookup
interface GigabitEthernet0/0
 ip address 192.0.2.2 255.255.255.0
 no shutdown
end
write memory
```

### SRV

```text
SRV> ip 192.0.2.10/24 192.0.2.1
SRV> save
```

## Vérification

1. Sur R2 : `ping srv.lab.test`. R2 interroge R1, obtient `192.0.2.10`, puis le ping réussit.
2. Sur R2 : `ping srv`. Le nom court fonctionne : R2 ajoute `.lab.test` grâce à `ip domain-name`.
3. Sur R2 : `show hosts`. Tu vois le domaine par défaut (`lab.test`), le serveur de noms (`192.0.2.1`) et les noms déjà résolus, gardés en mémoire.

## Pourquoi un routeur « gèle » sur une faute de frappe

Sur R2, change le serveur de noms pour une adresse qui n'existe pas :

```text
configure terminal
ip name-server 192.0.2.99
end
```

Tape ensuite une commande inexistante, par exemple `abcd`. IOS croit que c'est un nom de machine à joindre en Telnet, interroge le DNS, et attend une réponse qui ne vient pas : la console se fige plusieurs secondes.

Désactive la résolution :

```text
configure terminal
no ip domain-lookup
end
```

Retape `abcd` : l'erreur `Unknown command or computer name` s'affiche aussitôt. Sur un switch ou un routeur sans DNS, `no ip domain-lookup` est une bonne habitude.

Remets ensuite `ip name-server 192.0.2.1` et `ip domain-lookup` pour la suite.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `ping srv` échoue, `ping 192.0.2.10` marche | `show hosts` sur R2 : le serveur de noms et le domaine sont-ils présents ? `ip domain-lookup` est-il actif ? |
| `ping srv.lab.test` échoue | Le nom existe-t-il dans `show hosts` sur R1 ? `ip dns server` est-il actif sur R1 ? |

**Suite : [lab 03](lab-03-intermediaire-dhcp-dns.md).**
