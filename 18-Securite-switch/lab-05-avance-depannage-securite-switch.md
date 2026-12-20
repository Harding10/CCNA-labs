# Lab 05 — Dépanner la sécurité du switch

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCH-SECURITY-7C3AED?style=for-the-badge" alt="Domaine switch-security">
</div>

**Niveau : Avancé**

## Objectif

Un switch d'accès est protégé par Port Security, DHCP Snooping et DAI. Trois pannes sont introduites une par une. Pour chacune : observer, trouver quelle protection a réagi, corriger, prouver. Les solutions sont à la fin.

## Topologie

```text
PC-A ──(Gi0/1)── SW1 ──(Gi0/0)──── (Gi0/0) R1
PC-B (sert à la panne 2)
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `192.0.2.1/24`, serveur DHCP (`.100` à `.149`) |
| PC-A | e0 | DHCP |
| PC-B | e0 | DHCP |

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
interface GigabitEthernet0/0
 description VERS-R1
 switchport mode access
 switchport access vlan 10
 ip dhcp snooping trust
 ip arp inspection trust
 no shutdown
exit
interface GigabitEthernet0/1
 description PC-A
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
interface GigabitEthernet0/0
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

`PC-A> ip dhcp` : adresse `192.0.2.100`. `PC-A> ping 192.0.2.1 -c 2` : succès.

---

## Panne 1

Sur SW1 :

```text
configure terminal
interface GigabitEthernet0/0
 no ip dhcp snooping trust
end
```

Sur PC-A : `ip dhcp -x` puis `ip dhcp`.

**Symptôme.** PC-A n'obtient plus d'adresse. R1 reçoit pourtant la demande.
**À trouver :** la commande de SW1 qui montre quel port est de confiance, et pourquoi la réponse de R1 ne parvient pas à PC-A.

## Panne 2

Dans GNS3, débranche PC-A de `SW1 Gi0/1` et branche **PC-B** à sa place. Sur PC-B : `ip dhcp`.

**Symptôme.** PC-B n'obtient rien, alors que le câble est bon. Un message d'erreur apparaît sur la console de SW1.
**À trouver :** l'état du port dans `show interfaces status err-disabled`, et la MAC mémorisée dans la configuration.

## Panne 3

Sur SW1 (après avoir remis l'état normal) :

```text
configure terminal
interface GigabitEthernet0/0
 no ip arp inspection trust
end
```

Sur PC-A : `ping 192.0.2.1 -c 2` (PC-A garde son bail).

**Symptôme.** PC-A a son adresse mais n'atteint plus sa passerelle. La console de SW1 affiche des messages sur des ARP refusés.
**À trouver :** quel port reçoit les ARP jetés, et pourquoi ils ne correspondent à aucune entrée.

---

## Solutions

### Panne 1

**Cause.** Le port vers R1 n'est plus de confiance : SW1 reçoit l'offre DHCP de R1 sur un port non fiable, et la jette (seuls les ports de confiance peuvent émettre des réponses de serveur).
**Preuve.** `show ip dhcp snooping` : `Gi0/0` n'est pas listé dans les interfaces `Trusted`.
**Correction.**

```text
configure terminal
interface GigabitEthernet0/0
 ip dhcp snooping trust
end
```

### Panne 2

**Cause.** Port Security a mémorisé (`sticky`) la MAC de PC-A. PC-B a une autre MAC : c'est une violation, le port est coupé.
**Preuve.** `show interfaces status err-disabled` : `Gi0/1`, cause `psecure-violation`. `show running-config interface GigabitEthernet0/1` : une ligne `mac-address sticky` avec l'ancienne MAC.
**Correction.** Efface l'ancienne MAC et réactive le port :

```text
clear port-security sticky interface GigabitEthernet0/1
configure terminal
interface GigabitEthernet0/1
 shutdown
 no shutdown
end
```

PC-B apprend sa propre MAC à son premier trafic. Pour revenir à PC-A, refais l'opération en sens inverse.

### Panne 3

**Cause.** R1 a une adresse fixe : il n'a **aucune** entrée dans la table de snooping. Quand son port n'est plus de confiance, DAI vérifie ses réponses ARP contre cette table, ne trouve rien, et les jette. PC-A ne peut plus résoudre `192.0.2.1`.
**Preuve.** `show ip arp inspection interfaces` : `Gi0/0` en `Untrusted`. `show ip arp inspection statistics vlan 10` : `DHCP Drops` en hausse. `PC-A> arp` : pas d'entrée pour `192.0.2.1`.
**Correction.**

```text
configure terminal
interface GigabitEthernet0/0
 ip arp inspection trust
end
```

## À retenir

Ces trois protections se renforcent, mais chacune suppose ses ports de confiance : le port vers le serveur et le routeur doit être de confiance à la fois pour DHCP Snooping et pour DAI.
