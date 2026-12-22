# Lab 02 — Un SSID par VLAN : l'infrastructure filaire du Wi-Fi

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

**Niveau : Intermédiaire**

## Objectif

Un point d'accès diffuse deux réseaux sans fil : `BUREAU` (employés) et `INVITES` (visiteurs). Chaque SSID est rattaché à son VLAN, avec son réseau IP et son DHCP, et les invités sont isolés du réseau interne. Dans GNS3, on construit tout ce qui est **autour** de la radio.

## Scénario professionnel

Vous êtes administrateur réseau dans une entreprise accueillant régulièrement des visiteurs. La direction demande de séparer le Wi-Fi des employés (`BUREAU`, VLAN 10) de celui des visiteurs (`INVITES`, VLAN 20) sur l'infrastructure filaire existante, tout en empêchant les invités d'accéder au LAN interne.

Votre mission consiste à :

1. Configurer les VLAN 10 et 20 ainsi que les liens trunks sur SW1 et `AP-SIM`.
2. Mettre en place le routage inter-VLAN et deux pools DHCP sur R1 (`192.0.2.0/24` et `198.51.100.0/24`).
3. Appliquer une ACL sur la sous-interface des invités pour bloquer l'accès vers `192.0.2.0/24`.
4. Valider l'attribution DHCP de chaque client et confirmer l'isolation effective des invités.

## Topologie

Un switch `AP-SIM` remplace le point d'accès : son trunk vers le réseau est le même que celui d'un vrai AP, et ses ports d'accès représentent les clients de chaque SSID.

```text
Client BUREAU  ─(e0/2)┐
                       AP-SIM ──(e0/0)── (e0/1) SW1 ──(e0/0)── (f0/0) R1
Client INVITES ─(e0/3)┘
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
interface FastEthernet0/0
 description LIEN-FILAIRE-DE-L-AP
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
exit
interface GigabitEthernet2/0
 description CLIENT-SSID-BUREAU
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface GigabitEthernet3/0
 description CLIENT-SSID-INVITES
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
end
write memory
```

**Explication :**

- `vlan 10` / `vlan 20` : associe un VLAN distinct à chaque SSID (`BUREAU` et `INVITES`).
- `switchport trunk encapsulation dot1q` / `switchport mode trunk` : active le marquage 802.1Q sur le lien filaire de l'AP.
- `switchport trunk allowed vlan 10,20` : n'autorise que les VLAN des deux SSID sur le trunk.
- `switchport access vlan 10` / `20` et `spanning-tree portfast` : simulent l'attachement des clients à leur SSID sans délai STP.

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
 description TRUNK-VERS-R1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
exit
interface Ethernet0/1
 description PORT-VERS-AP
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
end
write memory
```

**Explication :**

- `switchport mode trunk` et `allowed vlan 10,20` : transportent les deux VLAN marqués de bout en bout entre `AP-SIM` et R1.
- `description` : documente le rôle respectif des liens vers le routeur et le point d'accès.

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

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

**Explication :**

- `interface FastEthernet0/0.10` / `.20` et `encapsulation dot1Q` : créent les sous-interfaces Router-on-a-Stick pour chaque VLAN/SSID.
- `ip access-list extended INVITES-ISOLES` : bloque le trafic des invités (`198.51.100.0/24`) vers le réseau interne (`192.0.2.0/24`) et autorise le reste.
- `ip access-group INVITES-ISOLES in` : filtre le trafic dès son entrée sur la passerelle des invités (`f0/0.20`).
- `lease 0 8` / `lease 0 1` : attribue un bail de 8 heures aux employés et de 1 heure aux visiteurs.

### Clients

```text
Client-BUREAU> ip dhcp
Client-INVITES> ip dhcp
```

**Explication :**

- `ip dhcp` : demande un bail IP dynamique sur chaque VPCS pour vérifier son rattachement au bon VLAN.

## Vérification

1. `Client-BUREAU> show ip` : adresse `192.0.2.100`, passerelle `192.0.2.1`.
2. `Client-INVITES> show ip` : adresse `198.51.100.100`, passerelle `198.51.100.1`. Chaque SSID reçoit le réseau de son VLAN.
3. Sur SW1 : `show interfaces trunk`. `e0/0` (vers R1) **et** `e0/1` (vers l'AP) sont en trunk avec les VLAN `10,20`.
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
| Les invités atteignent le réseau interne | L'ACL est-elle appliquée en `in` sur `f0/0.20` ? |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Configurer les VLAN 10 (`BUREAU`) et 20 (`INVITES`) ainsi que les trunks autorisant `10,20` sur `AP-SIM` et SW1.
- [ ] Mettre en place les sous-interfaces `f0/0.10` et `f0/0.20` et les pools DHCP correspondants sur R1.
- [ ] Vérifier avec `show interfaces trunk` et `show ip` que chaque client reçoit une IP dans son réseau respectif (`192.0.2.x` ou `198.51.100.x`).
- [ ] Appliquer l'ACL `INVITES-ISOLES` en entrée sur `f0/0.20` et confirmer le blocage vers `192.0.2.100` via `ping` et `show access-lists INVITES-ISOLES`.

**Résultat attendu :** être capable de segmenter plusieurs SSID sur des VLAN dédiés avec DHCP par VLAN et isolation des invités par ACL.
