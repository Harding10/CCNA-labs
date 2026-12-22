# Lab 04 — EtherChannel de couche 3

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ETHERCHANNEL-7C3AED?style=for-the-badge" alt="Domaine etherchannel">
</div>

**Niveau : Intermédiaire**

## Objectif

Regrouper deux câbles en un lien **routé** : le `Port-channel` porte directement une adresse IP, sans VLAN.

## Scénario professionnel

Vous êtes administrateur réseau chargé de moderniser la dorsale entre les switches de couche 3 SW1 et SW2. Plutôt qu'un trunk de couche 2, vous déployez un EtherChannel routé (`Port-channel2`, `10.0.0.0/30`) sur `e0/0-1`. Deux interfaces `Loopback1` (`192.0.2.1/24` et `198.51.100.1/24`) simulent les réseaux distants.

Votre mission consiste à :

1. Activer `ip routing` et créer `Port-channel2` (`no switchport`) avec son adresse IP sur SW1 et SW2.
2. Rattacher `e0/0-1` (`no switchport`) au `channel-group 2 mode active`.
3. Configurer les `Loopback1` et les routes statiques réciproques via `Port-channel2`.
4. Vérifier `Po2(RU)`, pinger les loopbacks et tester le maintien après coupure de `e0/1`.

## Topologie

```text
SW1 ──(e0/0)────(e0/0)── SW2
    ──(e0/1)────(e0/1)──
```

| Équipement | Interface | Adresse |
|---|---|---|
| SW1 | Port-channel2 | `10.0.0.1/30` |
| SW2 | Port-channel2 | `10.0.0.2/30` |
| SW1 | Loopback1 | `192.0.2.1/24` |
| SW2 | Loopback1 | `198.51.100.1/24` |

Les loopbacks représentent un réseau derrière chaque switch.

## Prérequis

[Lab 02](lab-02-intermediaire-etherchannel-trunk.md) et [Inter-VLAN, lab 03](../09-Inter-VLAN/lab-03-intermediaire-port-route.md). Ce lab demande que ton image route (`ip routing`).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
ip routing
interface Port-channel2
 description LIEN-ROUTE-VERS-SW2
 no switchport
 ip address 10.0.0.1 255.255.255.252
exit
interface range Ethernet0/0 - 1
 description MEMBRE-PO2
 no switchport
 channel-group 2 mode active
 no shutdown
exit
interface Loopback1
 ip address 192.0.2.1 255.255.255.0
exit
ip route 198.51.100.0 255.255.255.0 10.0.0.2
end
write memory
```

### SW2

```text
enable
configure terminal
hostname SW2
ip routing
interface Port-channel2
 description LIEN-ROUTE-VERS-SW1
 no switchport
 ip address 10.0.0.2 255.255.255.252
exit
interface range Ethernet0/0 - 1
 description MEMBRE-PO2
 no switchport
 channel-group 2 mode active
 no shutdown
exit
interface Loopback1
 ip address 198.51.100.1 255.255.255.0
exit
ip route 192.0.2.0 255.255.255.0 10.0.0.1
end
write memory
```

On crée l'interface `Port-channel` en couche 3 **avant** d'y rattacher les ports membres.

## Vérification

1. Sur SW1 : `show etherchannel summary`. `Po2(RU)` : `R` pour couche 3, `U` pour en service. Les ports sont `P`.
2. Sur SW1 : `ping 10.0.0.2`. Succès.
3. Sur SW1 : `ping 198.51.100.1 source Loopback1`. Succès : le trafic traverse le canal routé.
4. Sur SW1 : `show ip route`. Le réseau `10.0.0.0/30` est connecté via `Port-channel2`, et `198.51.100.0/24` est une route statique.
5. Coupe un câble (`shutdown` sur `e0/1` de SW1) : les pings continuent.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `Po2(RD)` ou `(RU)` avec ports `I` | `show etherchannel summary` sur **les deux** switches : mode `active` des deux côtés, `no switchport` sur les membres. |
| `no switchport` refusé sur un membre | Ton image ne route pas : ce lab n'est pas possible dessus, passe au lab suivant. |
| Le ping de `10.0.0.2` marche, pas celui des loopbacks | Les routes statiques (`show ip route`) et `source Loopback1`. |

**Suite : [lab 05](lab-05-avance-depannage-etherchannel.md).**
