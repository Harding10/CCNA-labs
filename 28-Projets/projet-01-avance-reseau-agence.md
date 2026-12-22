# Projet 01 — Le réseau de l'agence

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

**Niveau : Avancé**

## Cahier des charges

Une petite agence a deux services : le **bureau** (VLAN 10) et les **invités** (VLAN 20). Elle a deux switches et un routeur.

À réaliser :

1. Séparer le bureau et les invités avec deux VLAN, sur **deux switches** reliés par un trunk.
2. Un routeur unique assure la communication entre les VLAN (router-on-a-stick).
3. Les PC reçoivent leur adresse par DHCP, un pool par VLAN : `.100` à `.149`, le reste du réseau réservé aux équipements.
4. Les PC trouvent le routeur par son nom grâce à un DNS hébergé sur le routeur.
5. Le VLAN natif des trunks est inutilisé (VLAN 99), et seuls les VLAN nécessaires circulent.

## Scénario professionnel

Vous êtes administrateur réseau mandaté pour déployer de zéro le LAN d'une nouvelle agence accueillant des collaborateurs (VLAN 10 `BUREAU`) et des visiteurs (VLAN 20 `INVITES`). Les quatre postes doivent communiquer selon leurs besoins à travers SW1, SW2 et R1, avec un adressage automatique et une résolution de noms locale.

Votre mission consiste à :

1. Configurer les VLAN 10, 20 et le VLAN natif 99 sur SW1 et SW2 ainsi que des trunks sécurisés.
2. Déployer le routage inter-VLAN (router-on-a-stick) sur `f0/0.10` (`192.0.2.1/24`) et `f0/0.20` (`198.51.100.1/24`).
3. Configurer les pools DHCP `BUREAU` et `INVITES` (`.100` à `.149`) et le serveur DNS local sur R1.
4. Valider l'ensemble des tests de connectivité et diagnostiquer les deux pannes de vérification finales.

## Topologie

```text
PC-1 (V10) ─(e0/2)┐                                   ┌(e0/2)─ PC-2 (V10)
PC-3 (V20) ─(e0/3)┤ SW1 ──(e0/1)────────(e0/0)── SW2 ┤
                   │                                   └(e0/3)─ PC-4 (V20)
                (e0/0)
                   │
                (f0/0)
                   R1
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0.10 | `192.0.2.1/24` (VLAN 10 BUREAU) |
| R1 | f0/0.20 | `198.51.100.1/24` (VLAN 20 INVITES) |
| PC-1, PC-2 | e0 | DHCP, VLAN 10 |
| PC-3, PC-4 | e0 | DHCP, VLAN 20 |

| Nom DNS | Adresse |
|---|---|
| `r1.lab.test` | `192.0.2.1` |
| `passerelle-invites.lab.test` | `198.51.100.1` |

## Solution

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
vlan 20
 name INVITES
vlan 99
 name NATIF
exit
interface Ethernet0/0
 description TRUNK-VERS-R1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20,99
 switchport nonegotiate
 no shutdown
exit
interface Ethernet0/1
 description TRUNK-VERS-SW2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20,99
 switchport nonegotiate
 no shutdown
exit
interface Ethernet0/2
 description PC-1
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface Ethernet0/3
 description PC-3
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
end
write memory
```

### SW2

```text
enable
configure terminal
hostname SW2
vlan 10
 name BUREAU
vlan 20
 name INVITES
vlan 99
 name NATIF
exit
interface Ethernet0/0
 description TRUNK-VERS-SW1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20,99
 switchport nonegotiate
 no shutdown
exit
interface Ethernet0/2
 description PC-2
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface Ethernet0/3
 description PC-4
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
end
write memory
```

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

### R1

```text
enable
configure terminal
hostname R1
ip domain-name lab.test
interface FastEthernet0/0
 no shutdown
exit
interface FastEthernet0/0.10
 description PASSERELLE-BUREAU
 encapsulation dot1Q 10
 ip address 192.0.2.1 255.255.255.0
exit
interface FastEthernet0/0.20
 description PASSERELLE-INVITES
 encapsulation dot1Q 20
 ip address 198.51.100.1 255.255.255.0
exit
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp excluded-address 192.0.2.150 192.0.2.254
ip dhcp excluded-address 198.51.100.1 198.51.100.99
ip dhcp excluded-address 198.51.100.150 198.51.100.254
ip dhcp pool BUREAU
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
 dns-server 192.0.2.1
 domain-name lab.test
 lease 0 8
exit
ip dhcp pool INVITES
 network 198.51.100.0 255.255.255.0
 default-router 198.51.100.1
 dns-server 198.51.100.1
 domain-name lab.test
 lease 0 1
exit
ip dns server
ip host r1.lab.test 192.0.2.1
ip host passerelle-invites.lab.test 198.51.100.1
end
write memory
```

Les trunks du côté de R1 : l'interface `f0/0` de R1 n'a pas de VLAN natif configuré sur ses sous-interfaces : le VLAN 99 (natif) ne porte aucun trafic utile.

### PC

```text
PC-1> ip dhcp
PC-2> ip dhcp
PC-3> ip dhcp
PC-4> ip dhcp
```

## Liste de tests

| # | Test | Résultat attendu |
|---|---|---|
| 1 | `show ip` sur PC-1, PC-2 | Adresses `192.0.2.100` et `.101`, passerelle `192.0.2.1`, DNS `192.0.2.1` |
| 2 | `show ip` sur PC-3, PC-4 | Adresses `198.51.100.100` et `.101`, passerelle `198.51.100.1` |
| 3 | `PC-1> ping 192.0.2.1` | Réponse |
| 4 | `PC-1> ping <adresse de PC-2>` | Réponse (même VLAN, à travers le trunk SW1-SW2) |
| 5 | `PC-1> ping <adresse de PC-4>` | Réponse (VLAN différent, routé par R1) |
| 6 | `PC-1> ping r1.lab.test` | Le nom est résolu, réponse |
| 7 | `PC-3> ping passerelle-invites.lab.test` | Le nom est résolu, réponse |
| 8 | SW1 : `show interfaces trunk` | Deux trunks, natif `99`, VLAN autorisés `10,20,99` |
| 9 | R1 : `show ip dhcp binding` | Quatre baux, deux par réseau |
| 10 | R1 : `show ip route connected` | `192.0.2.0/24` via `f0/0.10`, `198.51.100.0/24` via `f0/0.20` |

## Défis de dépannage

Applique chaque panne seule, trouve la cause, corrige. Les solutions sont à la suite.

1. Sur SW2 : `interface Ethernet0/0` puis `switchport trunk allowed vlan 10`. Quels PC perdent leur adresse, et lesquels non ?
2. Sur R1 : `no ip dns server`. Qu'est-ce qui échoue encore, qu'est-ce qui marche ?

### Solutions

1. **PC-4** n'obtient plus d'adresse (VLAN 20 coupé sur SW2) ; PC-2 (VLAN 10) fonctionne. `show interfaces trunk` sur SW2 montre `10` seul. Correction : `switchport trunk allowed vlan 10,20,99`.
2. Les pings par **adresse IP** fonctionnent toujours ; les pings par **nom** échouent. Correction : `ip dns server`.
