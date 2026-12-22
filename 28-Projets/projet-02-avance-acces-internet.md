# Projet 02 — L'agence accède à Internet

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

**Niveau : Avancé**

## Cahier des charges

L'agence du [projet 01](projet-01-avance-reseau-agence.md) doit rejoindre le siège puis Internet.

À réaliser :

1. Relier l'agence (R1) au siège (R2) avec OSPF : R1 annonce ses deux réseaux, **sans** envoyer de messages OSPF vers les PC.
2. R2 est le routeur de bordure : il a une route par défaut vers le fournisseur d'accès (R3) et **l'annonce** à R1 par OSPF.
3. Tout le trafic privé de l'agence sort sous **une seule adresse publique** (PAT sur R2).
4. R3, le fournisseur d'accès, ne connaît aucun réseau privé.

## Scénario professionnel

Vous êtes ingénieur réseau en charge de raccorder l'agence (R1) au siège social (R2) et à la sortie Internet simulée par l'opérateur (R3, `198.18.0.1/32`). Les réseaux `192.0.2.0/24` et `198.51.100.0/24` doivent sortir sur Internet via l'adresse publique `203.0.113.2` sans être annoncés au fournisseur d'accès.

Votre mission consiste à :

1. Interconnecter R1 et R2 sur `10.0.12.0/30` et configurer OSPF (aire 0) avec des interfaces LAN passives sur R1.
2. Configurer sur R2 la route par défaut vers R3 (`203.0.113.1`) et sa diffusion dans OSPF.
3. Mettre en place la translation d'adresses PAT (`overload`) sur R2 pour tout le trafic privé de l'agence.
4. Vérifier les voisinages, les traductions NAT et résoudre les deux scénarios de panne proposés.

## Topologie

```text
[Agence : projet 01] R1 (f0/0)
                     R1 (g1/0) ──── (f0/0) R2 siège (g1/0) ──── (f0/0) R3 « Internet » (Loopback0)
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | g1/0 | `10.0.12.1/30` |
| R2 | f0/0 | `10.0.12.2/30` (inside) |
| R2 | g1/0 | `203.0.113.2/30` (outside) |
| R3 | f0/0 | `203.0.113.1/30` |
| R3 | Loopback0 | `198.18.0.1/32` (« Internet ») |

## Prérequis

Le projet 01 fonctionne. Ses configurations de SW1, SW2 et PC restent **inchangées**. Seul R1 reçoit des ajouts.

## Solution

### R1 (ajouts au projet 01)

```text
configure terminal
interface GigabitEthernet1/0
 description VERS-SIEGE
 ip address 10.0.12.1 255.255.255.252
 no shutdown
exit
router ospf 1
 router-id 1.1.1.1
 passive-interface FastEthernet0/0.10
 passive-interface FastEthernet0/0.20
 network 10.0.12.0 0.0.0.3 area 0
 network 192.0.2.0 0.0.0.255 area 0
 network 198.51.100.0 0.0.0.255 area 0
end
write memory
```

### R2 (siège et bordure)

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 description VERS-AGENCE
 ip address 10.0.12.2 255.255.255.252
 ip nat inside
 no shutdown
exit
interface GigabitEthernet1/0
 description VERS-INTERNET
 ip address 203.0.113.2 255.255.255.252
 ip nat outside
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 203.0.113.1
router ospf 1
 router-id 2.2.2.2
 network 10.0.12.0 0.0.0.3 area 0
 default-information originate
exit
access-list 1 permit 192.0.2.0 0.0.0.255
access-list 1 permit 198.51.100.0 0.0.0.255
ip nat inside source list 1 interface GigabitEthernet1/0 overload
end
write memory
```

### R3 (fournisseur d'accès)

```text
enable
configure terminal
hostname R3
interface FastEthernet0/0
 ip address 203.0.113.1 255.255.255.252
 no shutdown
exit
interface Loopback0
 description INTERNET-SIMULE
 ip address 198.18.0.1 255.255.255.255
end
write memory
```

R3 n'a **aucune** route vers les réseaux de l'agence : c'est le rôle du PAT de rendre leur trafic joignable.

## Liste de tests

| # | Test | Résultat attendu |
|---|---|---|
| 1 | R1 : `show ip ospf neighbor` | R2 (`2.2.2.2`) en `FULL` |
| 2 | R1 : `show ip route ospf` | Une route `O*E2 0.0.0.0/0` via `10.0.12.2` |
| 3 | R1 : `show ip protocols` | `f0/0.10` et `f0/0.20` dans les interfaces passives |
| 4 | `PC-1> ping 198.18.0.1` | Réponse |
| 5 | `PC-3> ping 198.18.0.1` | Réponse (VLAN invités aussi) |
| 6 | R2 : `show ip nat translations` | Les PC en `192.0.2.x` et `198.51.100.x` traduits en `203.0.113.2` |
| 7 | R3 : `ping 192.0.2.100` | **Échec** : R3 ne connaît pas le réseau privé |
| 8 | R3 : `show ip route` | Aucune route vers `192.0.2.0/24`, `198.51.100.0/24` ni `10.0.12.0/30` |
| 9 | `PC-1> trace 198.18.0.1` | `192.0.2.1`, `10.0.12.2`, `203.0.113.1`, `198.18.0.1` |

## Défis de dépannage

1. Sur R2 : `interface FastEthernet0/0` puis `no ip nat inside`. Le test 4 échoue, le test 1 reste bon. Pourquoi ?
2. Sur R2 : `router ospf 1` puis `no default-information originate`. Que perd R1 ?

### Solutions

1. R2 ne traduit plus : les paquets partent vers R3 avec une adresse source privée, et R3 ne sait pas y répondre. `show ip nat statistics` montre l'interface `inside` manquante. Correction : `ip nat inside`.
2. R1 perd la route par défaut : `show ip route ospf` n'affiche plus `O*E2`, plus aucun accès à `198.18.0.1`. Les voisinages restent en `FULL`. Correction : `default-information originate`.
