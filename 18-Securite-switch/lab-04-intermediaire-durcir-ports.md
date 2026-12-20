# Lab 04 — Durcir les ports d'un switch

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCH-SECURITY-7C3AED?style=for-the-badge" alt="Domaine switch-security">
</div>

**Niveau : Intermédiaire**

## Objectif

Appliquer les bonnes pratiques de base d'un switch d'accès : fermer les ports inutilisés, les ranger dans un VLAN sans usage, changer le VLAN natif du trunk, couper les négociations inutiles, limiter les tempêtes de diffusion.

## Topologie

```text
PC-A ──(Gi0/1)── SW1 ──(Gi0/0, trunk)── (Gi0/0) R1
                  │
          (Gi0/2) (Gi0/3)  ports inutilisés
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0.10 | `192.0.2.1/24` (VLAN 10) |
| PC-A | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |

## Prérequis

[Lab 01](lab-01-junior-port-security.md), [Trunk, lab 02](../08-Trunk/lab-02-intermediaire-vlan-autorises-natif.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
vlan 999
 name PARKING
exit
interface GigabitEthernet0/0
 description TRUNK-VERS-R1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
 switchport trunk allowed vlan 10
 switchport nonegotiate
 no shutdown
exit
interface GigabitEthernet0/1
 description PC-A
 switchport mode access
 switchport access vlan 10
 switchport nonegotiate
 spanning-tree portfast
 spanning-tree bpduguard enable
 storm-control broadcast level 20
 storm-control action shutdown
 no cdp enable
 no shutdown
exit
interface range GigabitEthernet0/2 - 3
 description INUTILISE
 switchport mode access
 switchport access vlan 999
 shutdown
exit
errdisable recovery cause bpduguard
errdisable recovery interval 300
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
 encapsulation dot1Q 10
 ip address 192.0.2.1 255.255.255.0
end
write memory
```

### PC-A

```text
PC-A> ip 192.0.2.10/24 192.0.2.1
```

## Vérification

1. `PC-A> ping 192.0.2.1 -c 2` : succès. Le durcissement n'a rien cassé.
2. Sur SW1 : `show interfaces status`. `Gi0/2` et `Gi0/3` sont `disabled`, dans le VLAN `999`. Branche un PC dessus : aucun lien ne monte.
3. Sur SW1 : `show vlan brief`. Le VLAN 999 `PARKING` contient `Gi0/2` et `Gi0/3`. Personne de légitime n'est dans ce VLAN.
4. Sur SW1 : `show interfaces trunk`. `Gi0/0` : `Native vlan 999`, VLAN autorisés `10`.
5. Sur SW1 : `show interfaces GigabitEthernet0/1 switchport`. `Negotiation of Trunking: Off` : le port ne peut pas être transformé en trunk par un attaquant.
6. Sur SW1 : `show storm-control broadcast`. Niveau de déclenchement `20.00%` et action `Shutdown` sur `Gi0/1`.
7. Sur SW1 : `show cdp neighbors`. Le port de PC-A n'y envoie plus de CDP (il n'y a rien à révéler à un poste).
8. Sur SW1 : `show errdisable recovery`. La récupération automatique de `bpduguard` est active au bout de 300 s.

## Le raisonnement

| Mesure | Ce qu'elle empêche |
|---|---|
| Ports inutilisés fermés et en VLAN 999 | Qu'un intrus branche un câble et entre sur le réseau |
| `switchport nonegotiate` | Qu'un appareil négocie un trunk par DTP |
| VLAN natif ≠ 1 sur les trunks | Les attaques par double étiquetage (VLAN hopping) |
| BPDU Guard + PortFast | Qu'un switch branché sur un port de PC perturbe STP |
| `storm-control` | Qu'une tempête de diffusion paralyse le réseau |
| `no cdp enable` sur les ports utilisateur | La fuite d'informations sur le matériel |

## À retenir

La sécurité d'un switch commence par fermer ce qui ne sert pas. La partie négligée de la plupart des réseaux est celle qu'on ne voit pas : les ports vides.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| PC-A ne joint plus R1 | `show interfaces trunk` : le VLAN 10 est-il autorisé ? R1 est-il bien en `Gi0/0.10` sans VLAN natif ? |
| `storm-control` refusé | Ton image ne le gère pas : saute cette ligne. |

**Suite : [lab 05](lab-05-avance-depannage-securite-switch.md).**
