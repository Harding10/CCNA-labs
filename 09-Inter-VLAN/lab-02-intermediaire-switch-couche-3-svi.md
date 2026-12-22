# Lab 02 — Switch de couche 3 avec interfaces VLAN (SVI)

<div align="center">
  <img src="https://img.shields.io/badge/LAB-02-2563EB?style=for-the-badge" alt="Lab 02">
  <img src="https://img.shields.io/badge/NIVEAU-INTERM%C3%89DIAIRE-D97706?style=for-the-badge" alt="Niveau intermédiaire">
  <img src="https://img.shields.io/badge/DOMAINE-INTER--VLAN-7C3AED?style=for-the-badge" alt="Domaine inter-vlan">
</div>

**Niveau : Intermédiaire**

## Objectif

Remplacer le routeur par un switch de couche 3 : chaque VLAN reçoit une interface virtuelle (SVI) qui sert de passerelle, et le switch route lui-même entre les VLAN.

## Scénario professionnel

Vous êtes administrateur réseau dans une entreprise où le trafic entre les VLAN 10 (`192.0.2.0/24`) et 20 (`198.51.100.0/24`) sature le lien vers le routeur. Pour gagner en performance, vous remplacez ce routage externe par un switch de couche 3 (SW1) portant les passerelles SVI de PC-1 et PC-3.

Votre mission consiste à :

1. Activer `ip routing` sur SW1 et créer les VLAN 10 et 20.
2. Configurer les SVI `Vlan10` (`192.0.2.1/24`) et `Vlan20` (`198.51.100.1/24`).
3. Affecter les ports `e0/1` et `e0/2` et définir les passerelles sur PC-1 et PC-3.
4. Vérifier l'état des SVI, la table de routage, puis tester `ping` et `trace`.

## Topologie

```text
PC-1 (VLAN 10) ──(e0/1)┐
                        SW1 (switch de couche 3)
PC-3 (VLAN 20) ──(e0/2)┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| SW1 | Vlan10 | `192.0.2.1/24` |
| SW1 | Vlan20 | `198.51.100.1/24` |
| PC-1 | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-3 | e0 | `198.51.100.10/24`, passerelle `198.51.100.1` |

## Prérequis

[Lab 01](lab-01-intermediaire-router-on-a-stick.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
ip routing
vlan 10
 name BUREAU
vlan 20
 name INVITES
exit
interface Vlan10
 description PASSERELLE-BUREAU
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
interface Vlan20
 description PASSERELLE-INVITES
 ip address 198.51.100.1 255.255.255.0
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

`ip routing` active la fonction de routage du switch. Sans elle, les interfaces VLAN existent mais ne routent pas.

### PC

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
PC-3> ip 198.51.100.10/24 198.51.100.1
```

## Vérification

1. Sur SW1 : `show ip interface brief`. `Vlan10` et `Vlan20` sont `up up` (elles montent seulement si un port actif existe dans le VLAN).
2. Sur SW1 : `show ip route`. Deux réseaux directement connectés, via `Vlan10` et `Vlan20`.
3. `PC-1> ping 192.0.2.1 -c 2` : la passerelle répond.
4. `PC-1> ping 198.51.100.10 -c 2` : succès, routé par SW1.
5. `PC-1> trace 198.51.100.10` : deux sauts, `192.0.2.1` puis `198.51.100.10`.

## À retenir

Une SVI est `up` seulement si son VLAN existe **et** qu'au moins un port actif y est rattaché. Pas de câble dans le VLAN 20 : `Vlan20` reste `down`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `ip routing` est refusé | Ton image de switch ne route pas : utilise un switch de couche 3 ou fais le lab 01. |
| Une SVI reste `down` | `show vlan brief` : le VLAN existe-t-il ? Un port y est-il connecté et actif ? |
| Le ping inter-VLAN échoue | `show ip route` : les deux réseaux sont-ils listés ? Les PC ont-ils la bonne passerelle ? |

**Suite : [lab 03](lab-03-intermediaire-port-route.md).**
