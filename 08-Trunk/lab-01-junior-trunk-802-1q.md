# Lab 01 — Trunk 802.1Q entre deux switches

<div align="center">
  <img src="https://img.shields.io/badge/LAB-01-2563EB?style=for-the-badge" alt="Lab 01">
  <img src="https://img.shields.io/badge/NIVEAU-JUNIOR-059669?style=for-the-badge" alt="Niveau junior">
  <img src="https://img.shields.io/badge/DOMAINE-TRUNKING-7C3AED?style=for-the-badge" alt="Domaine trunking">
</div>

**Niveau : Junior**

## Objectif

Relier deux switches par un trunk pour que les VLAN 10 et 20 existent des deux côtés, et vérifier que chaque VLAN traverse le câble.

## Scénario professionnel

Vous êtes technicien réseau dans une entreprise dont les équipes bureau (`192.0.2.0/24`) et invités (`198.51.100.0/24`) sont réparties sur SW1 et SW2. Un seul câble (`e0/0`) relie les deux commutateurs. Vous devez monter un trunk 802.1Q pour étendre les VLAN 10 et 20 des deux côtés.

Votre mission consiste à :

1. Créer les VLAN 10 (`BUREAU`) et 20 (`INVITES`) et affecter les ports des PC.
2. Configurer `e0/0` en trunk 802.1Q autorisant les VLAN 10 et 20 sur SW1 et SW2.
3. Vérifier le trunk avec `show interfaces trunk` et `show interfaces Ethernet0/0 switchport`.
4. Valider les pings intra-VLAN et confirmer l'absence de communication inter-VLAN.

## Topologie

```text
PC-1 (VLAN 10) ─(e0/2)┐                       ┌(e0/2)─ PC-2 (VLAN 10)
                       SW1 ──(e0/0)──(e0/0)── SW2
PC-3 (VLAN 20) ─(e0/3)┘                       └(e0/3)─ PC-4 (VLAN 20)
```

| Équipement | Adresse | VLAN |
|---|---|---|
| PC-1 | `192.0.2.10/24` | 10 |
| PC-2 | `192.0.2.11/24` | 10 |
| PC-3 | `198.51.100.10/24` | 20 |
| PC-4 | `198.51.100.11/24` | 20 |

## Prérequis

[VLAN, lab 01](../07-VLAN/lab-01-junior-creer-vlan.md).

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

**Explication :**

- `switchport trunk encapsulation dot1q` : impose l'étiquetage IEEE 802.1Q sur la liaison inter-switches `Ethernet0/0`.
- `switchport mode trunk` : active le mode trunk pour transporter plusieurs VLAN sur un même câble.
- `switchport trunk allowed vlan 10,20` : limite explicitement le trunk aux VLAN 10 et 20.
- `switchport access vlan 10` / `20` : affecte `Ethernet0/2` (PC-1) au VLAN 10 et `Ethernet0/3` (PC-3) au VLAN 20.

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

### PC

```text
PC-1> ip 192.0.2.10/24
PC-2> ip 192.0.2.11/24
PC-3> ip 198.51.100.10/24
PC-4> ip 198.51.100.11/24
```

## Vérification

1. Sur SW1 : `show interfaces trunk`. `e0/0` est en mode `on`, encapsulation `802.1q`, statut `trunking`, VLAN natif `1`. Les VLAN autorisés et actifs sont `10,20`.
2. Sur SW1 : `show interfaces Ethernet0/0 switchport`. Cherche `Operational Mode: trunk`.
3. `PC-1> ping 192.0.2.11 -c 2` : succès, le VLAN 10 traverse le trunk.
4. `PC-3> ping 198.51.100.11 -c 2` : succès, le VLAN 20 aussi.
5. `PC-1> ping 198.51.100.11 -c 2` : échec. Il n'y a pas de routage entre les VLAN.
6. Sur SW2 : `show mac address-table dynamic`. Les MAC de PC-1 et PC-3 apparaissent sur `e0/0` : elles sont apprises à travers le trunk.

## À retenir

Sur un trunk 802.1Q, chaque trame est étiquetée avec son numéro de VLAN, sauf celles du VLAN natif. Les deux extrémités doivent être configurées en trunk.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Un VLAN ne passe pas | `show interfaces trunk` : le VLAN est-il dans la liste « allowed » et « active » ? Existe-t-il sur **les deux** switches ? |
| `show interfaces trunk` est vide | Le mode du port : un seul côté en trunk ne suffit pas. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Créer les VLAN 10 (`BUREAU`) et 20 (`INVITES`) sur SW1 et SW2 et affecter les ports `Ethernet0/2` et `Ethernet0/3`.
- [ ] Configurer `Ethernet0/0` en trunk 802.1Q autorisant les VLAN 10 et 20 sur les deux switches.
- [ ] Vérifier le mode `trunking`, le VLAN natif `1` et les VLAN actifs avec `show interfaces trunk`.
- [ ] Valider que PC-1 joint PC-2 et PC-3 joint PC-4 à travers le trunk, mais que PC-1 ne joint pas PC-4.
- [ ] Observer les MAC de PC-1 et PC-3 apprises sur `Ethernet0/0` de SW2 via `show mac address-table dynamic`.

**Résultat attendu :** les VLAN 10 et 20 traversent le trunk 802.1Q entre SW1 et SW2 tout en restant isolés l'un de l'autre.

**Suite : [lab 02](lab-02-intermediaire-vlan-autorises-natif.md).**
