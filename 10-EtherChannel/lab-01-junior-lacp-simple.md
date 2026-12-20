# Lab 01 — EtherChannel LACP simple

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ETHERCHANNEL-7C3AED?style=for-the-badge" alt="Domaine etherchannel">
</div>

**Niveau : Junior**

## Objectif

Relier deux switches par deux câbles, constater que Spanning Tree en bloque un, puis les regrouper avec LACP pour qu'ils travaillent ensemble.

## Topologie

```text
                 ┌───(Gi0/0)────(Gi0/0)───┐
PC-A ──(Gi0/2)── SW1                      SW2 ──(Gi0/2)── PC-B
                 └───(Gi0/1)────(Gi0/1)───┘
```

| Équipement | Adresse | VLAN |
|---|---|---|
| PC-A | `192.0.2.10/24` | 10 |
| PC-B | `192.0.2.11/24` | 10 |

## Prérequis

[Trunk, lab 01](../08-Trunk/lab-01-junior-trunk-802-1q.md).

## Configuration

### Étape 1 — Sans EtherChannel

#### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
exit
interface range GigabitEthernet0/0 - 1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
exit
interface GigabitEthernet0/2
 description PC-A
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
end
```

#### SW2

Même configuration, avec `hostname SW2` et `description PC-B` sur `Gi0/2`.

#### PC

```text
PC-A> ip 192.0.2.10/24
PC-B> ip 192.0.2.11/24
```

Vérifie : `show spanning-tree vlan 10` sur le switch qui n'est **pas** racine. Un des deux ports est `Altn BLK` (bloqué) : un câble ne sert à rien. `PC-A> ping 192.0.2.11 -c 2` réussit.

### Étape 2 — Avec LACP

Sur **SW1 et SW2** :

```text
configure terminal
interface range GigabitEthernet0/0 - 1
 shutdown
 channel-group 1 mode active
 no shutdown
exit
interface Port-channel1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10
end
write memory
```

On arrête les ports avant de les regrouper pour éviter qu'ils se bloquent pendant le changement.

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

## Vérification

1. Sur SW1 : `show etherchannel summary`. `Po1(SU)`, protocole `LACP`, et `Gi0/0(P)` `Gi0/1(P)`.
2. Sur SW1 : `show interfaces trunk`. Le trunk s'appelle maintenant `Po1`, plus `Gi0/0` et `Gi0/1`.
3. Sur le switch non racine : `show spanning-tree vlan 10`. Le port `Po1` est en `Root FWD` : plus aucun port bloqué.
4. `PC-A> ping 192.0.2.11 -c 2` : succès.
5. Sur SW1 : `interface GigabitEthernet0/0` puis `shutdown`. Le ping de PC-A continue de répondre : le canal fonctionne sur un seul câble. `show etherchannel summary` montre `Gi0/0(D)`.
6. Remets `no shutdown` sur `Gi0/0`.

## À retenir

Les deux switches doivent avoir la **même** configuration sur tous les ports membres (mode, VLAN autorisés). La configuration se fait sur l'interface `Port-channel`, pas sur chaque port.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Les ports ne passent pas en `P` | `show etherchannel summary` sur **les deux** switches : le mode `active` est-il présent des deux côtés ? |
| `Po1(SD)` | Le canal est de couche 2 mais aucun port ne fonctionne : vérifie `no shutdown` sur les ports membres. |

**Suite : [lab 02](lab-02-intermediaire-etherchannel-trunk.md).**
