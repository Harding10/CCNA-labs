# Lab 01 — Un mauvais masque

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV4-7C3AED?style=for-the-badge" alt="Domaine ipv4">
</div>

**Niveau : Junior**

## Objectif

Voir ce que produit un masque différent sur deux PC du même switch : un PC peut croire que l'autre est « local » alors que l'autre le voit « à distance ».

## Topologie

```text
PC-A ──(Gi0/1)── SW1 ──(Gi0/2)── PC-B
```

| Équipement | Adresse |
|---|---|
| PC-A | `192.0.2.10/24` |
| PC-B | `192.0.2.130/25` |

Le réseau de PC-A est `192.0.2.0` à `192.0.2.255`. Celui de PC-B est `192.0.2.128` à `192.0.2.255` : il ne contient pas `192.0.2.10`.

## Prérequis

[Ping-ICMP, lab 01](../01-Ping-ICMP/lab-01-junior-premier-ping.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range GigabitEthernet0/1 - 2
 description PC
 switchport mode access
 spanning-tree portfast
 no shutdown
end
write memory
```

### PC-A et PC-B

```text
PC-A> ip 192.0.2.10/24
PC-B> ip 192.0.2.130/25
```

Aucune passerelle : c'est volontaire.

## Vérification

1. `PC-A> ping 192.0.2.130 -c 3`. **Échec.** PC-A pense que PC-B est dans son réseau : il envoie la requête (l'ARP réussit). PC-B reçoit la requête, mais pour répondre à `192.0.2.10` il doit passer par une passerelle : il pense que cette adresse est hors de son réseau, et il n'en a pas.
2. `PC-B> ping 192.0.2.10 -c 3`. **Échec** tout de suite : PC-B voit `192.0.2.10` hors de son réseau et n'a pas de passerelle pour l'atteindre.
3. `PC-A> arp` : l'entrée de `192.0.2.130` existe, preuve que PC-A a bien envoyé sa demande et reçu une réponse ARP.

## Corriger

Sur PC-B : `ip 192.0.2.130/24`. Les deux pings répondent.

## À retenir

Un PC décide seul, avec son masque, si une destination est « dans mon réseau » (il demande l'adresse MAC directement) ou « ailleurs » (il passe par la passerelle). Deux masques différents donnent deux avis différents sur le même réseau.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le ping marche malgré le masque | `show ip` sur PC-B : le masque est-il bien `/25` ? |

**Suite : [lab 02](lab-02-junior-decouper-en-26.md).**
