# Lab 02 — ACL étendue : bloquer Telnet, laisser le ping

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ACL-7C3AED?style=for-the-badge" alt="Domaine acl">
</div>

**Niveau : Intermédiaire**

## Objectif

Filtrer selon la source, la destination, le protocole **et** le port : interdire Telnet (TCP 23) de LAN A vers R3, tout en laissant le ping et le reste du trafic. Une ACL étendue se place près de la **source**.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[Lab 01](lab-01-junior-acl-standard.md). Reprends la configuration de SW-A, SW-B, R2, R3 et des PC du lab 01. Pour R1, remplace l'ACL par celle ci-dessous.

## Configuration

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
end
write memory
```

## Manipulation

### Avant l'ACL

1. Sur R2 : `telnet 198.51.100.20`. La connexion s'ouvre : `Password:`. Tape `Lab-Vty-2026`, puis `exit`.
2. `PC-1> ping 198.51.100.10 -c 2` : succès.

### Poser l'ACL

Sur R1 :

```text
configure terminal
ip access-list extended LAN-A-VERS-B
 remark Refuser Telnet vers R3
 deny tcp 192.0.2.0 0.0.0.255 host 198.51.100.20 eq 23
 remark Autoriser tout le reste
 permit ip any any
exit
interface GigabitEthernet0/0
 ip access-group LAN-A-VERS-B in
end
write memory
```

Lecture de la ligne `deny` : **protocole** `tcp`, **source** `192.0.2.0 0.0.0.255` (tout LAN A), **destination** `host 198.51.100.20` (R3), **port destination** `eq 23` (Telnet).

## Vérification

1. Sur R2 : `telnet 198.51.100.20` : **échec**, `Destination unreachable; gateway or host down` ou un délai dépassé.
2. `PC-1> ping 198.51.100.20 -c 2` : succès. Le ping est de l'ICMP, pas du TCP 23.
3. `PC-1> ping 198.51.100.10 -c 2` : succès.
4. Sur R1 : `show access-lists LAN-A-VERS-B`. Le compteur de la ligne `deny tcp` a augmenté après ton essai Telnet.
5. Sur R1 : `show ip interface GigabitEthernet0/0 | include access list`. `Inbound access list is LAN-A-VERS-B`.

## À retenir

- Étendue (100-199, 2000-2699 ou nommée) : source, destination, protocole, port.
- Placement : **près de la source**, pour ne pas faire traverser le réseau à du trafic qui sera refusé.
- Sans `permit ip any any`, le refus implicite bloquerait aussi le ping, le DNS, tout.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Telnet passe encore | L'ACL est-elle bien appliquée en `in` sur `Gi0/0` ? Le compteur de `deny` bouge-t-il ? |
| Tout est bloqué | La ligne `permit ip any any` est-elle présente après le `deny` ? |

**Suite : [lab 03](lab-03-intermediaire-acl-nommees-ordre.md).**
