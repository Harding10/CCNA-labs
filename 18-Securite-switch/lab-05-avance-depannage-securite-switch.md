# Lab 05 — Dépanner la sécurité du switch

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCH-SECURITY-7C3AED?style=for-the-badge" alt="Domaine switch-security">
</div>

**Niveau : Avancé**

## Objectif

Un switch d'accès est protégé par Port Security, DHCP Snooping et DAI. Trois pannes sont introduites une par une. Pour chacune : observer, trouver quelle protection a réagi, corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous intervenez en support niveau 2 sur le switch d'accès SW1 du VLAN 10 `BUREAU`, qui protège les accès utilisateurs vers le routeur et serveur DHCP R1 (`192.0.2.1/24`) grâce à Port Security, DHCP Snooping et DAI.

Trois incidents distincts sont ouverts par le helpdesk : PC-1 n'obtient plus de bail DHCP alors que R1 reçoit la demande, le remplacement par PC-2 sur `e0/1` échoue malgré un câble fonctionnel, et PC-1 perd l'accès à sa passerelle tout en conservant son bail IP.

Votre mission consiste à :

1. Vérifier le fonctionnement nominal de la maquette avant de reproduire chaque panne séparément.
2. Utiliser les commandes de diagnostic de SW1 et de PC-1/PC-2 pour identifier le mécanisme de sécurité en cause.
3. Corriger chaque anomalie sans désactiver inutilement la protection du switch.
4. Valider le rétablissement complet de l'attribution DHCP et de la connectivité vers R1.

## Topologie

```text
PC-1 ──(e0/1)── SW1 ──(e0/0)──── (f0/0) R1
PC-2 (sert à la panne 2)
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24`, serveur DHCP (`.100` à `.149`) |
| PC-1 | e0 | DHCP |
| PC-2 | e0 | DHCP |

## Prérequis

[Lab 01](lab-01-junior-port-security.md), [lab 02](lab-02-intermediaire-dhcp-snooping.md), [lab 03](lab-03-intermediaire-dai.md). Ce lab demande que ton image gère DHCP Snooping et DAI.

## Configuration de départ

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
exit
ip dhcp snooping
ip dhcp snooping vlan 10
no ip dhcp snooping information option
ip arp inspection vlan 10
interface Ethernet0/0
 description VERS-R1
 switchport mode access
 switchport access vlan 10
 ip dhcp snooping trust
 ip arp inspection trust
 no shutdown
exit
interface Ethernet0/1
 description PC-1
 switchport mode access
 switchport access vlan 10
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 spanning-tree portfast
 no shutdown
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp excluded-address 192.0.2.150 192.0.2.254
ip dhcp pool BUREAU
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
 lease 0 2
end
write memory
```

### Vérifier l'état normal

`PC-1> ip dhcp` : adresse `192.0.2.100`. `PC-1> ping 192.0.2.1 -c 2` : succès.

---

## Panne 1

Sur SW1 :

```text
configure terminal
interface Ethernet0/0
 no ip dhcp snooping trust
end
```

Sur PC-1 : `ip dhcp -x` puis `ip dhcp`.

**Symptôme.** PC-1 n'obtient plus d'adresse. R1 reçoit pourtant la demande.
**À trouver :** la commande de SW1 qui montre quel port est de confiance, et pourquoi la réponse de R1 ne parvient pas à PC-1.

## Panne 2

Dans GNS3, débranche PC-1 de `SW1 e0/1` et branche **PC-2** à sa place. Sur PC-2 : `ip dhcp`.

**Symptôme.** PC-2 n'obtient rien, alors que le câble est bon. Un message d'erreur apparaît sur la console de SW1.
**À trouver :** l'état du port dans `show interfaces status err-disabled`, et la MAC mémorisée dans la configuration.

## Panne 3

Sur SW1 (après avoir remis l'état normal) :

```text
configure terminal
interface Ethernet0/0
 no ip arp inspection trust
end
```

Sur PC-1 : `ping 192.0.2.1 -c 2` (PC-1 garde son bail).

**Symptôme.** PC-1 a son adresse mais n'atteint plus sa passerelle. La console de SW1 affiche des messages sur des ARP refusés.
**À trouver :** quel port reçoit les ARP jetés, et pourquoi ils ne correspondent à aucune entrée.

---

## Solutions

### Panne 1

**Cause.** Le port vers R1 n'est plus de confiance : SW1 reçoit l'offre DHCP de R1 sur un port non fiable, et la jette (seuls les ports de confiance peuvent émettre des réponses de serveur).
**Preuve.** `show ip dhcp snooping` : `e0/0` n'est pas listé dans les interfaces `Trusted`.
**Correction.**

```text
configure terminal
interface Ethernet0/0
 ip dhcp snooping trust
end
```

### Panne 2

**Cause.** Port Security a mémorisé (`sticky`) la MAC de PC-1. PC-2 a une autre MAC : c'est une violation, le port est coupé.
**Preuve.** `show interfaces status err-disabled` : `e0/1`, cause `psecure-violation`. `show running-config interface Ethernet0/1` : une ligne `mac-address sticky` avec l'ancienne MAC.
**Correction.** Efface l'ancienne MAC et réactive le port :

```text
clear port-security sticky interface Ethernet0/1
configure terminal
interface Ethernet0/1
 shutdown
 no shutdown
end
```

PC-2 apprend sa propre MAC à son premier trafic. Pour revenir à PC-1, refais l'opération en sens inverse.

### Panne 3

**Cause.** R1 a une adresse fixe : il n'a **aucune** entrée dans la table de snooping. Quand son port n'est plus de confiance, DAI vérifie ses réponses ARP contre cette table, ne trouve rien, et les jette. PC-1 ne peut plus résoudre `192.0.2.1`.
**Preuve.** `show ip arp inspection interfaces` : `e0/0` en `Untrusted`. `show ip arp inspection statistics vlan 10` : `DHCP Drops` en hausse. `PC-1> arp` : pas d'entrée pour `192.0.2.1`.
**Correction.**

```text
configure terminal
interface Ethernet0/0
 ip arp inspection trust
end
```

## À retenir

Ces trois protections se renforcent, mais chacune suppose ses ports de confiance : le port vers le serveur et le routeur doit être de confiance à la fois pour DHCP Snooping et pour DAI.
