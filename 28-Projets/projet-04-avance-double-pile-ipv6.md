# Projet 04 — L'agence en double pile IPv4 et IPv6

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

**Niveau : Avancé**

## Cahier des charges

L'agence continue de fonctionner en IPv4 (projets 01 à 03) et reçoit **en plus** de l'IPv6 : c'est le mode « double pile ».

À réaliser :

1. Chaque VLAN reçoit un préfixe IPv6 : `2001:db8:10:10::/64` pour le bureau, `2001:db8:10:20::/64` pour les invités.
2. R1 route l'IPv6 entre les VLAN et annonce les préfixes : les PC se configurent seuls (SLAAC).
3. Les invités n'atteignent pas le VLAN bureau en IPv6, comme en IPv4.
4. L'IPv4 continue de fonctionner sans aucune modification.

## Scénario professionnel

Vous êtes ingénieur réseau pilotant la migration progressive de l'agence vers IPv6 sans interruption de l'existant IPv4. La direction exige une coexistence double pile sur R1 et les postes PC-1 à PC-4, avec le même niveau de cloisonnement entre le bureau et les invités.

Votre mission consiste à :

1. Activer `ipv6 unicast-routing` sur R1 et adresser les sous-interfaces `f0/0.10` (`2001:db8:10:10::1/64`) et `f0/0.20` (`2001:db8:10:20::1/64`).
2. Activer l'auto-configuration SLAAC (`ip auto`) sur les quatre PC en parallèle de leur bail DHCPv4.
3. Appliquer l'ACL IPv6 `INVITES-V6-IN` sur `f0/0.20` pour bloquer l'accès invité vers le VLAN bureau.
4. Vérifier le bon fonctionnement simultané IPv4/IPv6 et analyser les deux défis de dépannage.

## Topologie

Celle du [projet 01](projet-01-avance-reseau-agence.md). Les switches ne changent pas : ils transportent l'IPv6 comme l'IPv4.

| Équipement | Interface | Adresse IPv4 | Adresse IPv6 |
|---|---|---|---|
| R1 | f0/0.10 | `192.0.2.1/24` | `2001:db8:10:10::1/64` |
| R1 | f0/0.20 | `198.51.100.1/24` | `2001:db8:10:20::1/64` |
| PC-1, PC-2 | e0 | DHCP | SLAAC dans `2001:db8:10:10::/64` |
| PC-3, PC-4 | e0 | DHCP | SLAAC dans `2001:db8:10:20::/64` |

## Prérequis

Les projets 01 et 03 fonctionnent. Seul **R1** reçoit des ajouts. Le projet 03 est facultatif : si tu ne l'as pas fait, saute l'ACL IPv6 à la fin.

## Solution

### R1 (ajouts)

```text
configure terminal
ipv6 unicast-routing
interface FastEthernet0/0.10
 ipv6 address 2001:db8:10:10::1/64
exit
interface FastEthernet0/0.20
 ipv6 address 2001:db8:10:20::1/64
exit
ipv6 access-list INVITES-V6-IN
 deny ipv6 2001:db8:10:20::/64 2001:db8:10:10::/64
 permit ipv6 any any
exit
interface FastEthernet0/0.20
 ipv6 traffic-filter INVITES-V6-IN in
end
write memory
```

`ipv6 unicast-routing` active le routage **et** l'envoi des annonces de routeur (RA) : c'est elles qui font fabriquer leur adresse aux PC. Rien à changer sur les switches.

### PC (en plus de l'IPv4)

```text
PC-1> ip auto
PC-2> ip auto
PC-3> ip auto
PC-4> ip auto
```

L'adresse IPv4 obtenue par `ip dhcp` reste en place : le PC porte les deux.

## Liste de tests

| # | Test | Résultat attendu |
|---|---|---|
| 1 | `PC-1> show ip` | L'adresse IPv4 `192.0.2.x` **et** une adresse IPv6 `2001:db8:10:10:...` |
| 2 | `PC-3> show ip` | IPv4 `198.51.100.x` et IPv6 `2001:db8:10:20:...` |
| 3 | `PC-1> ping 192.0.2.1` | Réponse (IPv4 inchangée) |
| 4 | `PC-1> ping 2001:db8:10:10::1` | Réponse (passerelle IPv6) |
| 5 | `PC-1> ping <IPv6 de PC-2>` | Réponse (même VLAN, à travers le trunk) |
| 6 | `PC-1> ping <IPv6 de PC-4>` | Réponse (VLAN 20, routé par R1) |
| 7 | `PC-3> ping 2001:db8:10:10::1` | **Échec** : refusé par `INVITES-V6-IN` |
| 8 | R1 : `show ipv6 interface brief` | Les deux sous-interfaces portent leur adresse globale et une `FE80::` |
| 9 | R1 : `show ipv6 route connected` | Les deux préfixes `/64` en `C` |
| 10 | R1 : `show ipv6 neighbors` | Les PC, avec leurs adresses SLAAC |
| 11 | R1 : `show ipv6 access-list` | Compteur de la ligne `deny` en hausse après le test 7 |

## À retenir

- **Double pile** : les deux protocoles tournent ensemble sur les mêmes interfaces, indépendamment l'un de l'autre. C'est la méthode de transition la plus courante.
- Une même politique de sécurité doit exister **dans les deux protocoles** : une ACL IPv4 ne filtre pas l'IPv6. Oublier l'IPv6 laisse une porte ouverte.
- Un PC double pile préfère souvent l'IPv6 s'il en dispose.

## Défis de dépannage

1. Sur R1 : `no ipv6 unicast-routing`. Qu'est-ce qui cesse de fonctionner, et l'IPv4 est-elle touchée ?
2. Sur R1 : retire `ipv6 traffic-filter INVITES-V6-IN in` de `f0/0.20`. Quel test change de résultat ?

### Solutions

1. R1 ne route plus l'IPv6 et n'envoie plus d'annonces : les tests 4 à 6 échouent après expiration des adresses. L'IPv4 n'est pas affectée. Correction : `ipv6 unicast-routing`.
2. Le test 7 réussit : les invités atteignent maintenant le VLAN bureau en IPv6, alors que l'IPv4 reste protégée. Correction : `ipv6 traffic-filter INVITES-V6-IN in`.
