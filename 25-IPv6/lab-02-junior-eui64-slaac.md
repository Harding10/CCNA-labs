# Lab 02 — EUI-64 et SLAAC

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

**Niveau : Junior**

## Objectif

Laisser IPv6 fabriquer l'adresse tout seul : le routeur annonce le préfixe, le PC y ajoute un identifiant construit à partir de sa MAC (SLAAC). Sur le routeur, EUI-64 fait de même.

## Scénario professionnel

Vous êtes technicien réseau et devez simplifier l'attribution d'adresses IPv6 sur un réseau local où les administrateurs ne souhaitent pas maintenir de serveur DHCP ni saisir d'adresses manuellement sur chaque poste. Le segment `2001:db8:10:1::/64` doit permettre l'auto-configuration des équipements connectés à SW1.

Votre mission consiste à :

1. Activer `ipv6 unicast-routing` sur R1 et configurer `f0/0` avec le préfixe `2001:db8:10:1::/64` en mode `eui-64`.
2. Configurer PC-1 et PC-2 en auto-configuration SLAAC (`ip auto`).
3. Vérifier comment l'identifiant d'interface EUI-64 de R1 est dérivé de l'adresse MAC de `f0/0`.
4. Confirmer l'émission des annonces de routeur (RA), la passerelle apprise et la connectivité entre PC-1 et R1.

## Topologie

```text
PC-1 ──(e0/1)── SW1 ──(e0/0)── (f0/0) R1
PC-2 ──(e0/2)──┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `2001:db8:10:1::/64` + EUI-64 |
| PC-1, PC-2 | e0 | Auto-configurée (SLAAC) |

## Prérequis

[Lab 01](lab-01-junior-adressage-ipv6.md).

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
interface range Ethernet0/1 - 2
 spanning-tree portfast
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
ipv6 unicast-routing
interface FastEthernet0/0
 description LAN
 ipv6 address 2001:db8:10:1::/64 eui-64
 no shutdown
end
write memory
```

Avec `eui-64`, R1 complète les 64 bits restants à partir de la MAC de `f0/0`. Tant que `ipv6 unicast-routing` est actif, R1 envoie aussi des annonces de routeur (RA) qui contiennent le préfixe `2001:db8:10:1::/64`.

### PC

```text
PC-1> ip auto
PC-2> ip auto
```

## Vérification

1. Sur R1 : `show interfaces FastEthernet0/0 | include address`. Note l'adresse MAC, par exemple `0050.7966.6800`.
2. Sur R1 : `show ipv6 interface brief`. L'adresse globale se termine par un identifiant dérivé de cette MAC.
3. Compare : pour une MAC `AABB.CCDD.EEFF`, l'identifiant EUI-64 est `A8BB:CCFF:FEDD:EEFF`. La MAC est coupée en deux, `FFFE` est insérée au milieu, et le **7e bit** du premier octet est inversé (`AA` devient `A8`, `00` devient `02`).
4. Sur PC-1 : `show ipv6`. Une adresse globale en `2001:db8:10:1:...` construite par le PC lui-même, et une adresse locale `fe80::...`. La passerelle affichée est l'adresse locale au lien de R1.
5. `PC-1> ping 2001:db8:10:1::<identifiant de R1>` : succès. Utilise l'adresse lue à l'étape 2.
6. Sur R1 : `show ipv6 interface FastEthernet0/0`. La ligne `ND router advertisements are sent every 200 seconds` confirme les RA.
7. Sur R1 : `show ipv6 neighbors` : PC-1 et PC-2 apparaissent avec leurs adresses auto-configurées.

## SLAAC en une phrase

Le routeur annonce « le préfixe de ce réseau est `2001:db8:10:1::/64`, et je suis la passerelle » ; chaque hôte compose lui-même son adresse. Pas de serveur DHCP.

## À retenir

- Identifiant EUI-64 = MAC coupée en deux, `FFFE` au milieu, 7e bit inversé.
- SLAAC ne distribue ni DNS ni autre option : pour cela, on y ajoute DHCPv6 (lab 05).

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `ip auto` n'obtient rien | `ipv6 unicast-routing` est-il activé ? Sans lui, R1 n'envoie pas de RA. Attends quelques secondes. |
| L'EUI-64 ne ressemble pas à la MAC | Regarde la MAC de l'**interface** (`show interfaces`), pas du châssis. |

**Suite : [lab 03](lab-03-intermediaire-routage-statique-ipv6.md).**
