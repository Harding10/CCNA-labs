# Lab 04 — Deux VLAN, deux pools DHCP

<div align="center">
  <img src="https://img.shields.io/badge/LAB-04-2563EB?style=for-the-badge" alt="Lab 04">
  <img src="https://img.shields.io/badge/NIVEAU-INTERM%C3%89DIAIRE-D97706?style=for-the-badge" alt="Niveau intermédiaire">
  <img src="https://img.shields.io/badge/DOMAINE-DHCP-7C3AED?style=for-the-badge" alt="Domaine dhcp">
</div>

**Niveau : Intermédiaire**

## Objectif

R1 sert deux réseaux depuis une seule interface (router-on-a-stick) : un pool BUREAU pour le VLAN 10 et un pool INVITES pour le VLAN 20. Chaque PC reçoit une adresse du pool de son VLAN, quel que soit le switch auquel il est branché.

## Scénario professionnel

Vous êtes administrateur réseau dans une entreprise qui sépare désormais le trafic des collaborateurs (`VLAN 10 — BUREAU`, `192.0.2.0/24`) de celui des visiteurs (`VLAN 20 — INVITES`, `198.51.100.0/24`). Les deux populations sont réparties sur les switches `SW1` et `SW2`, et le routeur `R1` doit assurer à la fois le routage inter-VLAN et la distribution DHCP de chaque sous-réseau.

Votre mission consiste à :

1. Créer les VLAN 10 et 20, les trunks `802.1Q` et les ports d'accès sur `SW1` et `SW2`.
2. Configurer le router-on-a-stick (`f0/0.10` et `f0/0.20`), les exclusions et les pools `BUREAU` et `INVITES` sur `R1`.
3. Attribuer automatiquement les adresses à `PC-1`, `PC-2`, `PC-3` et `PC-4` et vérifier que chacun reçoit un bail du bon VLAN.
4. Valider les baux sur `R1` ainsi que la connectivité intra-VLAN et inter-VLAN.

## Topologie

```text
                      R1
                    (f0/0)
                       │
                    (e0/1)
PC-1 (VLAN 10) ─(e0/2)  SW1  (e0/0) ─── (e0/0)  SW2 ─(e0/2)─ PC-2 (VLAN 10)
PC-3 (VLAN 20) ─(e0/3)                              (e0/3)─ PC-4 (VLAN 20)
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0.10 | `192.0.2.1/24` (VLAN 10 BUREAU) |
| R1 | f0/0.20 | `198.51.100.1/24` (VLAN 20 INVITES) |
| PC-1, PC-2 | e0 | DHCP, VLAN 10 |
| PC-3, PC-4 | e0 | DHCP, VLAN 20 |

Chaque pool distribue `.100` à `.149` de son réseau. Exclusions : `.1` à `.99` et `.150` à `.254`.

## Prérequis

[Lab 03](lab-03-intermediaire-dhcp-exclusions-hotes-statiques.md) (VLAN, trunk, router-on-a-stick).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
vlan 20
 name INVITES
exit
interface Ethernet0/0
 description TRUNK-VERS-SW2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
exit
interface Ethernet0/1
 description TRUNK-VERS-R1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
exit
interface Ethernet0/2
 description PC-1-BUREAU
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface Ethernet0/3
 description PC-3-INVITES
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
end
write memory
```

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

### SW2

```text
enable
configure terminal
hostname SW2
vlan 10
 name BUREAU
vlan 20
 name INVITES
exit
interface Ethernet0/0
 description TRUNK-VERS-SW1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
exit
interface Ethernet0/2
 description PC-2-BUREAU
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface Ethernet0/3
 description PC-4-INVITES
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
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
 dns-server 192.0.2.53
 domain-name bureau.lab
 lease 0 2
exit
ip dhcp pool INVITES
 network 198.51.100.0 255.255.255.0
 default-router 198.51.100.1
 lease 0 1
end
write memory
```

R1 choisit le pool selon l'interface qui reçoit la demande : une demande arrivée par `f0/0.20` est servie par le pool du réseau `198.51.100.0/24`.

### PC-1, PC-2, PC-3, PC-4

```text
ip dhcp
```

## Vérification

1. `show ip` sur chaque PC :
   - PC-1 et PC-2 : adresses en `192.0.2.100` et `.101`, passerelle `192.0.2.1`.
   - PC-3 et PC-4 : adresses en `198.51.100.100` et `.101`, passerelle `198.51.100.1`.
2. Sur R1 : `show ip dhcp binding` : quatre baux, deux par réseau.
3. Sur R1 : `show ip dhcp pool` : deux pools, chacun avec 2 adresses louées.
4. `ping` de PC-1 vers PC-2 : même VLAN, à travers le trunk SW1-SW2.
5. `ping` de PC-1 vers PC-4 : VLANs différents, le trafic passe par R1.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Les PC du VLAN 20 n'ont pas d'adresse | `show interfaces trunk` sur SW1 et SW2 (VLAN 20 autorisé ?), `show ip dhcp pool` sur R1. |
| Un PC reçoit une adresse du mauvais réseau | `show vlan brief` : le port est-il dans le bon VLAN ? |
| Le ping PC-1 vers PC-4 échoue | `show ip interface brief` sur R1 : `f0/0.10` et `f0/0.20` doivent être `up up`. |

## Remise à zéro

Sur les PC : `ip dhcp -x`. Sur R1 : `clear ip dhcp binding *`.

**Suite : [lab 05](lab-05-intermediaire-dhcp-relais.md)** (le serveur DHCP sort de R1), puis [lab 06](lab-06-avance-depannage-dhcp.md) (dépannage sur cette maquette).
