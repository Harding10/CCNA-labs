# Lab 02 — VLAN voix : un port, deux VLAN

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-VLAN-7C3AED?style=for-the-badge" alt="Domaine vlan">
</div>

**Niveau : Intermédiaire**

## Objectif

Configurer un port d'accès qui sert un PC (VLAN de données) et un téléphone IP (VLAN voix), sur deux switches reliés par un trunk, et vérifier le résultat.

## Topologie

```text
PC-A ──(Gi0/1)┐                              ┌(Gi0/1)── SRV-VOIX
              SW1 ──(Gi0/0)──── (Gi0/0) SW2  │
TEL-TEST (Gi0/2)┘                            └(Gi0/2)── PC-B
```

| Équipement | Adresse | VLAN |
|---|---|---|
| PC-A | `192.0.2.10/24` | données 10 BUREAU (+ voix 150 sur le port) |
| PC-B | `192.0.2.11/24` | données 10 BUREAU (+ voix 150 sur le port) |
| TEL-TEST | `198.51.100.10/24` | voix 150 |
| SRV-VOIX | `198.51.100.20/24` | voix 150 |

TEL-TEST représente un téléphone qui envoie son trafic dans le VLAN voix. Un vrai téléphone IP n'existe pas dans GNS3 : sur les ports PC-A et PC-B, on vérifie la configuration.

## Prérequis

[Lab 01](lab-01-junior-creer-vlan.md) et [Trunk, lab 01](../08-Trunk/lab-01-junior-trunk-802-1q.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
vlan 150
 name VOIX
exit
interface GigabitEthernet0/0
 description TRUNK-VERS-SW2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,150
 no shutdown
exit
interface GigabitEthernet0/1
 description POSTE-A (PC + telephone)
 switchport mode access
 switchport access vlan 10
 switchport voice vlan 150
 spanning-tree portfast
 no shutdown
exit
interface GigabitEthernet0/2
 description TEL-TEST
 switchport mode access
 switchport access vlan 150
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
vlan 150
 name VOIX
exit
interface GigabitEthernet0/0
 description TRUNK-VERS-SW1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,150
 no shutdown
exit
interface GigabitEthernet0/1
 description SRV-VOIX
 switchport mode access
 switchport access vlan 150
 spanning-tree portfast
 no shutdown
exit
interface GigabitEthernet0/2
 description POSTE-B (PC + telephone)
 switchport mode access
 switchport access vlan 10
 switchport voice vlan 150
 spanning-tree portfast
 no shutdown
end
write memory
```

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

### PC

```text
PC-A> ip 192.0.2.10/24
PC-B> ip 192.0.2.11/24
TEL-TEST> ip 198.51.100.10/24
SRV-VOIX> ip 198.51.100.20/24
```

## Vérification

1. Sur SW1 : `show interfaces GigabitEthernet0/1 switchport`. Cherche `Access Mode VLAN: 10 (BUREAU)` et `Voice VLAN: 150 (VOIX)`.
2. Sur SW1 : `show interfaces trunk`. Les VLAN 10 et 150 sont autorisés et actifs sur `Gi0/0`.
3. `PC-A> ping 192.0.2.11 -c 2` : succès à travers le trunk (VLAN 10).
4. `TEL-TEST> ping 198.51.100.20 -c 2` : succès à travers le trunk (VLAN 150).
5. `PC-A> ping 198.51.100.20 -c 2` : échec. Données et voix sont deux réseaux séparés, sans routeur entre eux.
6. Sur SW1 : `show vlan brief`. `Gi0/1` est listé dans le VLAN 10 (le VLAN voix est géré à part et n'apparaît pas à cet endroit).

## À retenir

Le téléphone apprend son VLAN voix grâce au protocole de découverte (CDP ou LLDP-MED), envoie ses trames **étiquetées** 150, et laisse passer celles du PC **non étiquetées** dans le VLAN 10.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le ping voix échoue | `show interfaces trunk` : le VLAN 150 est-il autorisé des deux côtés ? Existe-t-il sur les deux switches ? |
| `Voice VLAN` indique `none` | La commande `switchport voice vlan 150` est-elle sur le bon port ? |

**Suite : [lab 03](lab-03-avance-depannage-vlan.md).**
