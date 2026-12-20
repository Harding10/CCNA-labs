# Lab 02 — Un SSID par VLAN : l'infrastructure filaire du Wi-Fi

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

**Niveau : Intermédiaire**

## Objectif

Un point d'accès diffuse deux réseaux sans fil : `BUREAU` (employés) et `INVITES` (visiteurs). Chaque SSID est rattaché à son VLAN, avec son réseau IP et son DHCP, et les invités sont isolés du réseau interne. Dans GNS3, on construit tout ce qui est **autour** de la radio.

## Topologie

Un switch `AP-SIM` remplace le point d'accès : son trunk vers le réseau est le même que celui d'un vrai AP, et ses ports d'accès représentent les clients de chaque SSID.

```text
Client BUREAU  ─(Gi0/2)┐
                       AP-SIM ──(Gi0/0)── (Gi0/1) SW1 ──(Gi0/0)── (Gi0/0) R1
Client INVITES ─(Gi0/3)┘
```

| SSID | VLAN | Réseau | Passerelle | Pool DHCP |
|---|---|---|---|---|
| BUREAU | 10 | `192.0.2.0/24` | `192.0.2.1` | `.100` à `.149` |
| INVITES | 20 | `198.51.100.0/24` | `198.51.100.1` | `.100` à `.149` |

## Prérequis

[Lab 01](lab-01-junior-wifi-simple-packet-tracer.md), [Inter-VLAN, lab 01](../09-Inter-VLAN/lab-01-intermediaire-router-on-a-stick.md) et [DHCP, lab 04](../05-DHCP/lab-04-intermediaire-dhcp-deux-vlan.md).

## Configuration

### AP-SIM (le « point d'accès »)

```text
enable
configure terminal
hostname AP-SIM
vlan 10
 name SSID-BUREAU
vlan 20
 name SSID-INVITES
exit
interface GigabitEthernet0/0
 description LIEN-FILAIRE-DE-L-AP
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
exit
interface GigabitEthernet0/2
 description CLIENT-SSID-BUREAU
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface GigabitEthernet0/3
 description CLIENT-SSID-INVITES
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
end
write memory
```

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
interface GigabitEthernet0/0
 description TRUNK-VERS-R1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
exit
interface GigabitEthernet0/1
 description PORT-VERS-AP
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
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
 ip access-group INVITES-ISOLES in
exit
ip access-list extended INVITES-ISOLES
 deny ip 198.51.100.0 0.0.0.255 192.0.2.0 0.0.0.255
 permit ip any any
exit
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp excluded-address 192.0.2.150 192.0.2.254
ip dhcp excluded-address 198.51.100.1 198.51.100.99
ip dhcp excluded-address 198.51.100.150 198.51.100.254
ip dhcp pool BUREAU
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
 lease 0 8
exit
ip dhcp pool INVITES
 network 198.51.100.0 255.255.255.0
 default-router 198.51.100.1
 lease 0 1
end
write memory
```

### Clients

```text
Client-BUREAU> ip dhcp
Client-INVITES> ip dhcp
```

## Vérification

1. `Client-BUREAU> show ip` : adresse `192.0.2.100`, passerelle `192.0.2.1`.
2. `Client-INVITES> show ip` : adresse `198.51.100.100`, passerelle `198.51.100.1`. Chaque SSID reçoit le réseau de son VLAN.
3. Sur SW1 : `show interfaces trunk`. `Gi0/0` (vers R1) **et** `Gi0/1` (vers l'AP) sont en trunk avec les VLAN `10,20`.
4. `Client-BUREAU> ping 192.0.2.1 -c 2` et `Client-INVITES> ping 198.51.100.1 -c 2` : succès.
5. **Isolation des invités.** `Client-INVITES> ping 192.0.2.100 -c 2` : **échec** (refusé par l'ACL). Sur R1 : `show access-lists INVITES-ISOLES` : le compteur de la ligne `deny` a augmenté.
6. Les invités gardent l'accès au reste : leur trafic vers un autre réseau (par exemple une route par défaut vers Internet, non configurée ici) passerait par la ligne `permit ip any any`.

## Les modes de point d'accès

| Mode | Gestion | Lien filaire de l'AP |
|---|---|---|
| Autonome | Configuré seul, un SSID par VLAN directement sur l'AP | Trunk si plusieurs VLAN |
| Léger (lightweight) | Géré par un contrôleur (WLC) via CAPWAP | Port d'accès dans le VLAN de gestion ; les VLAN des clients sont portés par le contrôleur |

Le lab simule un AP **autonome** : l'AP porte lui-même les VLAN, donc le port du switch est un trunk.

## À retenir

Le Wi-Fi à plusieurs SSID est du VLAN : un SSID = un VLAN = un réseau IP = un pool DHCP. L'isolation des invités se fait côté routeur avec une ACL, pas sur la radio.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Un client n'obtient pas d'adresse | `show interfaces trunk` sur SW1 et AP-SIM : le VLAN est-il autorisé ? `show ip dhcp pool` sur R1. |
| Les invités atteignent le réseau interne | L'ACL est-elle appliquée en `in` sur `Gi0/0.20` ? |
