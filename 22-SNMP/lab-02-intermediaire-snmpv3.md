# Lab 02 — SNMPv3 et accès limité

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SNMP-7C3AED?style=for-the-badge" alt="Domaine snmp">
</div>

**Niveau : Intermédiaire**

## Objectif

Remplacer la communauté en clair par un compte SNMPv3 avec authentification et chiffrement, et limiter l'accès SNMP à ta seule machine de supervision.

## Scénario professionnel

Vous êtes administrateur réseau et la supervision SNMPv2c en clair sur le routeur R1 ne respecte plus la politique de sécurité de l'entreprise.

La direction exige le passage à SNMPv3 avec authentification et chiffrement complets (`authPriv`), ainsi que le filtrage des requêtes pour n'autoriser que la station de supervision légitime (`192.168.122.1`).

Votre mission consiste à :

1. Créer l'ACL standard `SNMP-GESTIONNAIRE` autorisant uniquement `192.168.122.1` et restreindre la communauté v2c existante.
2. Configurer une vue de lecture, un groupe SNMPv3 exigeant le niveau `priv` et l'utilisateur `LAB-MON` (SHA et AES-128).
3. Vérifier les requêtes valides depuis votre machine et le refus en cas de mauvaise clé, de niveau `authNoPriv` ou d'adresse source non autorisée.
4. Contrôler l'utilisateur, le groupe et les compteurs d'ACL sur R1.

## Topologie

Celle du [lab 01](lab-01-junior-snmpv2c.md) : R1 relié au nœud NAT, ta machine comme gestionnaire (`192.168.122.1`).

## Prérequis

[Lab 01](lab-01-junior-snmpv2c.md).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address dhcp
 no shutdown
exit
ip access-list standard SNMP-GESTIONNAIRE
 permit host 192.168.122.1
exit
snmp-server community Lab-Lecture-2026 RO SNMP-GESTIONNAIRE
snmp-server view VUE-LECTURE iso included
snmp-server group GRP-V3 v3 priv read VUE-LECTURE access SNMP-GESTIONNAIRE
snmp-server user LAB-MON GRP-V3 v3 auth sha Lab-Auth-2026 priv aes 128 Lab-Priv-2026
snmp-server location Laboratoire-GNS3
end
write memory
```

| Commande | Effet |
|---|---|
| `snmp-server community ... RO SNMP-GESTIONNAIRE` | La communauté v2c n'est acceptée que depuis l'ACL |
| `snmp-server view VUE-LECTURE iso included` | Définit ce que le compte peut lire (toute la MIB) |
| `snmp-server group GRP-V3 v3 priv ...` | Un groupe v3 qui **exige** authentification et chiffrement (`priv`) |
| `snmp-server user LAB-MON ...` | Le compte, avec SHA pour l'authentification et AES-128 pour le chiffrement |

Le compte SNMPv3 n'apparaît **pas** dans `show running-config` : c'est normal, ses clés sont dérivées des mots de passe.

## Vérification

Sur ta machine :

1. SNMPv3 complet :

```text
snmpget -v3 -l authPriv -u LAB-MON -a SHA -A Lab-Auth-2026 -x AES -X Lab-Priv-2026 <IP-R1> 1.3.6.1.2.1.1.5.0
```

   Résultat : `sysName.0 = STRING: R1`.

2. Mauvaise clé de chiffrement : remplace `Lab-Priv-2026` par `faux-mot-de-passe` : erreur d'authentification (`Authentication failure`) ou de déchiffrement.
3. Niveau de sécurité trop faible : `-l authNoPriv` (sans `-x` ni `-X`) : refusé, le groupe exige `priv`.
4. v2c depuis ta machine : `snmpget -v2c -c Lab-Lecture-2026 <IP-R1> 1.3.6.1.2.1.1.5.0` : fonctionne, car `192.168.122.1` est dans l'ACL.
5. Sur R1 : `show snmp user`. Le compte `LAB-MON`, groupe `GRP-V3`, protocoles `SHA` et `AES128`. `show snmp group` : le groupe en niveau `priv`.
6. Sur R1 : `show access-lists SNMP-GESTIONNAIRE`. Le compteur de la ligne `permit` augmente à chaque requête.

### Fermer l'accès aux autres machines

Sur R1, change l'ACL pour une autre adresse :

```text
configure terminal
ip access-list standard SNMP-GESTIONNAIRE
 no permit host 192.168.122.1
 permit host 192.168.122.99
end
```

Relance un `snmpget` : `Timeout: No Response`. Remets `192.168.122.1`.

## Comparaison

| | SNMPv2c | SNMPv3 |
|---|---|---|
| Identification | Communauté (un mot de passe commun) | Compte nommé |
| Authentification | Aucune réelle | Oui (SHA) |
| Chiffrement | Non | Oui (AES) |
| Usage recommandé | Laboratoire | Production |

## À retenir

Sur un réseau réel : SNMPv3 `priv`, une vue limitée à ce qui est utile, un accès restreint par ACL à la machine de supervision.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `Timeout` en v3 | L'ACL contient-elle bien l'adresse de ta machine ? Les mots de passe font-ils au moins 8 caractères ? |
| `Unknown user name` | `show snmp user` : le compte existe-t-il ? Il faut le recréer si tu as modifié le groupe. |
| Erreur d'algorithme | Utilise exactement `-a SHA -x AES` : `AES` signifie AES-128 pour Net-SNMP. |

**Suite : [lab 03](lab-03-intermediaire-traps.md).**
