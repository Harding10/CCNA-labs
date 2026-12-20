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

## Topologie

```text
PC-A (V10) ─(Gi0/2)┐                                   ┌(Gi0/2)─ PC-B (V10)
PC-C (V20) ─(Gi0/3)┤ SW1 ──(Gi0/1)────────(Gi0/0)── SW2 ┤
                   │                                   └(Gi0/3)─ PC-D (V20)
                (Gi0/0)
                   │
                (Gi0/0)
                   R1
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0.10 | `192.0.2.1/24` (VLAN 10 BUREAU) |
| R1 | Gi0/0.20 | `198.51.100.1/24` (VLAN 20 INVITES) |
| PC-A, PC-B | e0 | DHCP, VLAN 10 |
| PC-C, PC-D | e0 | DHCP, VLAN 20 |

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
interface GigabitEthernet0/0
 description TRUNK-VERS-R1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20,99
 switchport nonegotiate
 no shutdown
exit
interface GigabitEthernet0/1
 description TRUNK-VERS-SW2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20,99
 switchport nonegotiate
 no shutdown
exit
interface GigabitEthernet0/2
 description PC-A
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface GigabitEthernet0/3
 description PC-C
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
interface GigabitEthernet0/0
 description TRUNK-VERS-SW1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20,99
 switchport nonegotiate
 no shutdown
exit
interface GigabitEthernet0/2
 description PC-B
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface GigabitEthernet0/3
 description PC-D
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
interface GigabitEthernet0/0
 no shutdown
exit
interface GigabitEthernet0/0.10
 description PASSERELLE-BUREAU
 encapsulation dot1Q 10
 ip address 192.0.2.1 255.255.255.0
exit
interface GigabitEthernet0/0.20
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

Les trunks du côté de R1 : l'interface `Gi0/0` de R1 n'a pas de VLAN natif configuré sur ses sous-interfaces : le VLAN 99 (natif) ne porte aucun trafic utile.

### PC

```text
PC-A> ip dhcp
PC-B> ip dhcp
PC-C> ip dhcp
PC-D> ip dhcp
```

## Liste de tests

| # | Test | Résultat attendu |
|---|---|---|
| 1 | `show ip` sur PC-A, PC-B | Adresses `192.0.2.100` et `.101`, passerelle `192.0.2.1`, DNS `192.0.2.1` |
| 2 | `show ip` sur PC-C, PC-D | Adresses `198.51.100.100` et `.101`, passerelle `198.51.100.1` |
| 3 | `PC-A> ping 192.0.2.1` | Réponse |
| 4 | `PC-A> ping <adresse de PC-B>` | Réponse (même VLAN, à travers le trunk SW1-SW2) |
| 5 | `PC-A> ping <adresse de PC-D>` | Réponse (VLAN différent, routé par R1) |
| 6 | `PC-A> ping r1.lab.test` | Le nom est résolu, réponse |
| 7 | `PC-C> ping passerelle-invites.lab.test` | Le nom est résolu, réponse |
| 8 | SW1 : `show interfaces trunk` | Deux trunks, natif `99`, VLAN autorisés `10,20,99` |
| 9 | R1 : `show ip dhcp binding` | Quatre baux, deux par réseau |
| 10 | R1 : `show ip route connected` | `192.0.2.0/24` via `Gi0/0.10`, `198.51.100.0/24` via `Gi0/0.20` |

## Défis de dépannage

Applique chaque panne seule, trouve la cause, corrige. Les solutions sont à la suite.

1. Sur SW2 : `interface GigabitEthernet0/0` puis `switchport trunk allowed vlan 10`. Quels PC perdent leur adresse, et lesquels non ?
2. Sur R1 : `no ip dns server`. Qu'est-ce qui échoue encore, qu'est-ce qui marche ?

### Solutions

1. **PC-D** n'obtient plus d'adresse (VLAN 20 coupé sur SW2) ; PC-B (VLAN 10) fonctionne. `show interfaces trunk` sur SW2 montre `10` seul. Correction : `switchport trunk allowed vlan 10,20,99`.
2. Les pings par **adresse IP** fonctionnent toujours ; les pings par **nom** échouent. Correction : `ip dns server`.
