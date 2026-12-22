# Lab 01 — Router-on-a-stick

<div align="center">
  <img src="https://img.shields.io/badge/LAB-01-2563EB?style=for-the-badge" alt="Lab 01">
  <img src="https://img.shields.io/badge/NIVEAU-INTERM%C3%89DIAIRE-D97706?style=for-the-badge" alt="Niveau intermédiaire">
  <img src="https://img.shields.io/badge/DOMAINE-INTER--VLAN-7C3AED?style=for-the-badge" alt="Domaine inter-vlan">
</div>

**Niveau : Intermédiaire**

## Objectif

Faire communiquer le VLAN 10 et le VLAN 20 grâce à un seul lien entre le switch et le routeur, divisé en deux sous-interfaces.

## Scénario professionnel

Vous êtes administrateur réseau dans une agence équipée de SW1 pour séparer les VLAN 10 (`192.0.2.0/24`) et 20 (`198.51.100.0/24`). La direction veut que PC-1 joigne PC-3 sans acheter de switch de couche 3. Un seul lien relie SW1 (`e0/0`) à R1 (`f0/0`) : vous devez déployer une architecture router-on-a-stick.

Votre mission consiste à :

1. Configurer `e0/0` sur SW1 en trunk 802.1Q autorisant les VLAN 10 et 20.
2. Créer sur R1 les sous-interfaces `f0/0.10` (`192.0.2.1/24`) et `f0/0.20` (`198.51.100.1/24`).
3. Renseigner les passerelles par défaut sur PC-1 et PC-3.
4. Vérifier les routes de R1 et valider le routage inter-VLAN avec `ping` et `trace`.

## Topologie

```text
PC-1 (VLAN 10) ──(e0/1)┐
                        SW1 ──(e0/0)──── (f0/0) R1
PC-3 (VLAN 20) ──(e0/2)┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0.10 | `192.0.2.1/24` |
| R1 | f0/0.20 | `198.51.100.1/24` |
| PC-1 | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-3 | e0 | `198.51.100.10/24`, passerelle `198.51.100.1` |

## Prérequis

[VLAN, lab 01](../07-VLAN/lab-01-junior-creer-vlan.md) et [Trunk, lab 01](../08-Trunk/lab-01-junior-trunk-802-1q.md).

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
 description TRUNK-VERS-R1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
exit
interface Ethernet0/1
 description PC-1
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface Ethernet0/2
 description PC-3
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
interface FastEthernet0/0
 description TRUNK-VERS-SW1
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
end
write memory
```

L'interface physique `f0/0` n'a pas d'adresse : seules les sous-interfaces en ont.

### PC

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
PC-3> ip 198.51.100.10/24 198.51.100.1
```

## Vérification

1. Sur R1 : `show ip interface brief`. `f0/0` est `up up`, `f0/0.10` et `f0/0.20` aussi, avec leurs adresses.
2. Sur R1 : `show ip route connected`. Les deux réseaux, `192.0.2.0/24` via `f0/0.10` et `198.51.100.0/24` via `f0/0.20`.
3. `PC-1> ping 192.0.2.1 -c 2` et `PC-3> ping 198.51.100.1 -c 2` : chaque passerelle répond.
4. `PC-1> ping 198.51.100.10 -c 2` : succès, de VLAN en VLAN.
5. `PC-1> trace 198.51.100.10` : deux sauts, `192.0.2.1` puis `198.51.100.10`. Le paquet est passé par R1.
6. Sur SW1 : `show interfaces trunk`. `e0/0` est en trunk, VLAN `10,20`.

## À retenir

Le paquet de PC-1 entre dans R1 par la sous-interface du VLAN 10, est routé, et ressort par la sous-interface du VLAN 20 : il traverse le même câble physique deux fois, dans deux VLAN différents.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Une passerelle ne répond pas | `show ip interface brief` : la sous-interface est-elle `up up` ? Son tag (`encapsulation dot1Q 20`) correspond-il au VLAN ? |
| Les deux passerelles répondent mais le ping inter-VLAN échoue | Passerelles des PC (`show ip`). |

**Suite : [lab 02](lab-02-intermediaire-switch-couche-3-svi.md).**
