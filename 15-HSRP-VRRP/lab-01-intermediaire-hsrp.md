# Lab 01 — HSRP : une passerelle qui ne tombe pas

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-HSRP-VRRP-7C3AED?style=for-the-badge" alt="Domaine hsrp-vrrp">
</div>

**Niveau : Intermédiaire**

## Objectif

Faire partager l'adresse `192.0.2.1` à deux routeurs : R1 est actif, R2 en secours. PC-1 utilise cette adresse virtuelle comme passerelle.

## Scénario professionnel

Vous êtes administrateur réseau d'un site utilisant le LAN `192.0.2.0/24` (PC-1 raccordé via SW1) et relié au réseau distant `203.0.113.0/24` derrière R3. Pour éliminer le point de défaillance unique constitué par une passerelle physique, votre entreprise vous demande de déployer HSRP entre R1 (`192.0.2.2`) et R2 (`192.0.2.3`) autour d'une adresse virtuelle unique `192.0.2.1`.

Votre mission consiste à :

1. Configurer le groupe HSRP `1` sur R1 (priorité `110`, `preempt`) et R2 (priorité `100`, `preempt`) avec l'adresse virtuelle `192.0.2.1`.
2. Vérifier les rôles `Active` et `Standby` ainsi que l'adresse MAC virtuelle générée avec `show standby brief` et `show standby`.
3. Contrôler que PC-1 joint la passerelle virtuelle et `203.0.113.1` en utilisant cette adresse comme passerelle.
4. Confirmer via `arp` et `trace` sur PC-1 que le trafic passe bien par l'adresse MAC virtuelle et par R1.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[OSPF, lab 02](../14-OSPF/lab-02-intermediaire-router-id-passive.md) (OSPF est utilisé ici sans être expliqué) et [Switch de base](../03-Switch-de-base/README.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range Ethernet0/0 - 2
 switchport mode access
 no shutdown
exit
interface Ethernet0/2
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
 description LAN
 ip address 192.0.2.2 255.255.255.0
 standby 1 ip 192.0.2.1
 standby 1 priority 110
 standby 1 preempt
 no shutdown
exit
interface GigabitEthernet1/0
 description VERS-R3
 ip address 10.0.13.1 255.255.255.252
 no shutdown
exit
router ospf 1
 router-id 1.1.1.1
 passive-interface FastEthernet0/0
 network 192.0.2.0 0.0.0.255 area 0
 network 10.0.13.0 0.0.0.3 area 0
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 description LAN
 ip address 192.0.2.3 255.255.255.0
 standby 1 ip 192.0.2.1
 standby 1 priority 100
 standby 1 preempt
 no shutdown
exit
interface GigabitEthernet1/0
 description VERS-R3
 ip address 10.0.23.1 255.255.255.252
 no shutdown
exit
router ospf 1
 router-id 2.2.2.2
 passive-interface FastEthernet0/0
 network 192.0.2.0 0.0.0.255 area 0
 network 10.0.23.0 0.0.0.3 area 0
end
write memory
```

### R3

```text
enable
configure terminal
hostname R3
interface FastEthernet0/0
 ip address 10.0.13.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet1/0
 ip address 10.0.23.2 255.255.255.252
 no shutdown
exit
interface Loopback0
 ip address 203.0.113.1 255.255.255.0
 ip ospf network point-to-point
exit
router ospf 1
 router-id 3.3.3.3
 network 10.0.13.0 0.0.0.3 area 0
 network 10.0.23.0 0.0.0.3 area 0
 network 203.0.113.0 0.0.0.255 area 0
end
write memory
```

### PC-1

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
PC-1> save
```

## Vérification

1. Sur R1 : `show standby brief`. Une ligne : `f0/0`, groupe `1`, priorité `110`, `P` (preempt), état **`Active`**, adresse virtuelle `192.0.2.1`.
2. Sur R2 : `show standby brief` : état **`Standby`**.
3. Sur R1 : `show standby`. Lis `Virtual MAC address is 0000.0c07.ac01` : l'adresse MAC virtuelle d'un groupe HSRP 1 (`ac` suivi du numéro de groupe).
4. `PC-1> ping 192.0.2.1 -c 2` : la passerelle virtuelle répond.
5. `PC-1> ping 203.0.113.1 -c 3` : succès vers « Internet ».
6. `PC-1> arp` : l'entrée de `192.0.2.1` porte la **MAC virtuelle** `0000.0c07.ac01`, et non celle d'un des routeurs.
7. `PC-1> trace 203.0.113.1` : le premier saut est `192.0.2.2` (R1, l'actif) : c'est lui qui route.

## À retenir

- Les PC ne connaissent que l'adresse virtuelle : ils ne remarquent pas qu'un routeur a remplacé l'autre.
- Le routeur de priorité la plus haute est actif. Sans `preempt`, un routeur qui revient ne reprend pas le rôle actif ; avec `preempt`, si.
- La priorité par défaut est `100`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Les deux routeurs sont `Active` | Même numéro de groupe et même adresse virtuelle des deux côtés ? Le switch relie-t-il les deux routeurs ? |
| `Init` sur une interface | L'interface est-elle `up up` ? |
| `PC-1` ne joint pas `203.0.113.1` | `show ip route ospf` sur R3 : voit-il `192.0.2.0/24` ? |

**Suite : [lab 02](lab-02-intermediaire-hsrp-bascule-track.md).**
