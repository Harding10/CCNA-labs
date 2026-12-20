# Lab 01 — ACL standard

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ACL-7C3AED?style=for-the-badge" alt="Domaine acl">
</div>

**Niveau : Junior**

## Objectif

Bloquer un seul PC (PC-B) pour qu'il n'atteigne plus le réseau des serveurs, sans toucher aux autres. Une ACL standard filtre uniquement sur l'adresse **source**, donc on la place près de la **destination**.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[Routage statique, lab 02](../13-Routage-statique/lab-02-junior-routes-statiques-3-routeurs.md).

## Configuration

### SW-A

```text
enable
configure terminal
hostname SW-A
interface range GigabitEthernet0/0 - 3
 switchport mode access
 no shutdown
exit
interface range GigabitEthernet0/1 - 3
 spanning-tree portfast
end
write memory
```

### SW-B

```text
enable
configure terminal
hostname SW-B
interface range GigabitEthernet0/0 - 2
 switchport mode access
 no shutdown
exit
interface range GigabitEthernet0/1 - 2
 spanning-tree portfast
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 description LAN-A
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet0/1
 description LAN-B
 ip address 198.51.100.1 255.255.255.0
 no shutdown
exit
access-list 10 remark BLOQUER-PC-B
access-list 10 deny host 192.0.2.11
access-list 10 permit any
interface GigabitEthernet0/1
 ip access-group 10 out
end
write memory
```

### R2 (client)

```text
enable
configure terminal
hostname R2
interface GigabitEthernet0/0
 ip address 192.0.2.2 255.255.255.0
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 192.0.2.1
end
write memory
```

### R3 (serveur Telnet)

```text
enable
configure terminal
hostname R3
enable secret Lab-Enable-2026
interface GigabitEthernet0/0
 ip address 198.51.100.20 255.255.255.0
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 198.51.100.1
line vty 0 4
 password Lab-Vty-2026
 login
end
write memory
```

### PC et serveur

```text
PC-A> ip 192.0.2.10/24 192.0.2.1
PC-B> ip 192.0.2.11/24 192.0.2.1
SRV> ip 198.51.100.10/24 198.51.100.1
```

## Vérification

1. `PC-A> ping 198.51.100.10 -c 2` : succès.
2. `PC-B> ping 198.51.100.10 -c 2` : **échec**. VPCS affiche un message du type « administratively filtered » : R1 refuse le paquet à la sortie vers LAN B.
3. `PC-B> ping 192.0.2.1 -c 2` : succès. L'ACL n'est pas sur l'interface de LAN A : PC-B joint toujours son routeur.
4. Sur R2 : `ping 198.51.100.10` : succès.
5. Sur R1 : `show access-lists`. Chaque ligne a un compteur : `deny host 192.0.2.11 (… matches)` et `permit any (… matches)`.
6. Sur R1 : `show ip interface GigabitEthernet0/1 | include access list`. `Outgoing access list is 10`.

## À retenir

- Standard (numéros 1-99 et 1300-1999) : filtre sur la source seulement. À placer **près de la destination**, sinon on bloque aussi ce qu'on ne voulait pas bloquer.
- Sans le `permit any`, tout serait refusé : l'ACL se termine par un refus implicite.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| PC-B passe encore | L'ACL est-elle appliquée : `show ip interface Gi0/1` ? Dans le bon sens (`out`) ? |
| Plus personne ne passe | Le `permit any` est-il présent ? |

**Suite : [lab 02](lab-02-intermediaire-acl-etendue.md).**
