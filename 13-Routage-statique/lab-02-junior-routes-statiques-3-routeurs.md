# Lab 02 — Routes statiques sur trois routeurs

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STATIC-ROUTING-7C3AED?style=for-the-badge" alt="Domaine static-routing">
</div>

**Niveau : Junior**

## Objectif

Relier deux LAN séparés par trois routeurs avec des routes statiques, comprendre la différence entre « prochain saut » et « interface de sortie », et voir pourquoi la seconde peut s'appuyer sur le proxy ARP.

## Topologie

```text
PC-A ─(Gi0/1) SW-A (Gi0/0)─(Gi0/0) R1 (Gi0/1)─(Gi0/0) R2 (Gi0/1)─(Gi0/0) R3 (Gi0/1)─(Gi0/0) SW-C ─(Gi0/1) PC-C
```

Le détail des adresses est dans le [README](README.md). PC-D (`203.0.113.200`) se branche sur `SW-C Gi0/2` ; il sert au lab 05.

## Prérequis

[Lab 01](lab-01-junior-lire-table-routage.md).

## Configuration

### SW-A et SW-C

```text
enable
configure terminal
hostname SW-A
interface range GigabitEthernet0/0 - 2
 switchport mode access
 no shutdown
exit
interface range GigabitEthernet0/1 - 2
 spanning-tree portfast
end
write memory
```

Même configuration sur SW-C, avec `hostname SW-C`.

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
 description VERS-R2
 ip address 10.0.12.1 255.255.255.252
 no shutdown
exit
ip route 203.0.113.0 255.255.255.0 10.0.12.2
ip route 10.0.23.0 255.255.255.252 10.0.12.2
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
interface GigabitEthernet0/0
 description VERS-R1
 ip address 10.0.12.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet0/1
 description VERS-R3
 ip address 10.0.23.1 255.255.255.252
 no shutdown
exit
ip route 192.0.2.0 255.255.255.0 10.0.12.1
ip route 203.0.113.0 255.255.255.0 10.0.23.2
end
write memory
```

### R3

```text
enable
configure terminal
hostname R3
interface GigabitEthernet0/0
 description VERS-R2
 ip address 10.0.23.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet0/1
 description LAN-C
 ip address 203.0.113.1 255.255.255.0
 no shutdown
exit
ip route 192.0.2.0 255.255.255.0 10.0.23.1
ip route 10.0.12.0 255.255.255.252 10.0.23.1
end
write memory
```

### PC

```text
PC-A> ip 192.0.2.10/24 192.0.2.1
PC-C> ip 203.0.113.10/24 203.0.113.1
PC-D> ip 203.0.113.200/24 203.0.113.1
```

## Vérification

1. `show ip route static` sur chaque routeur : les routes écrites ci-dessus, avec `[1/0]`.
2. `PC-A> ping 203.0.113.10 -c 3` et `PC-A> ping 203.0.113.200 -c 3` : succès.
3. `PC-C> ping 192.0.2.10 -c 3` : succès dans l'autre sens.
4. `PC-A> trace 203.0.113.10` : quatre sauts, `192.0.2.1`, `10.0.12.2`, `10.0.23.2`, puis `203.0.113.10`.

**Règle :** chaque routeur doit connaître **tous** les réseaux de la maquette, y compris les liaisons entre routeurs : à l'aller **et** au retour.

## Expérience — l'interface de sortie à la place du prochain saut

Sur R1, remplace la route vers le LAN C :

```text
configure terminal
no ip route 203.0.113.0 255.255.255.0 10.0.12.2
ip route 203.0.113.0 255.255.255.0 GigabitEthernet0/1
end
```

1. `show ip route 203.0.113.10` : la route apparaît comme `directly connected, GigabitEthernet0/1`.
2. `PC-A> ping 203.0.113.10 -c 3` : **fonctionne**. R1 envoie une demande ARP **pour la destination finale** sur le lien, et R2 y répond à la place de PC-C grâce au proxy ARP.
3. Sur R2 : `interface GigabitEthernet0/0` puis `no ip proxy-arp`. Sur R1 : `clear arp-cache`. Retente le ping : **échec**. Personne ne répond à l'ARP.
4. Corrige avec une route qui indique les deux :

```text
configure terminal
no ip route 203.0.113.0 255.255.255.0 GigabitEthernet0/1
ip route 203.0.113.0 255.255.255.0 GigabitEthernet0/1 10.0.12.2
end
```

5. Sur R2, remets `ip proxy-arp` sur `GigabitEthernet0/0`.

## À retenir

Sur un lien Ethernet, écris toujours le **prochain saut** (ou l'interface **et** le prochain saut). L'interface seule ne marche que grâce au proxy ARP, ce qui est fragile et charge le réseau.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le ping aller-retour échoue | `show ip route` sur chaque routeur : y a-t-il une route vers **les deux** LAN et vers les liaisons ? |
| `trace` s'arrête sur des `*` | Le dernier routeur affiché ne sait pas renvoyer sa réponse. |

**Suite : [lab 03](lab-03-intermediaire-route-par-defaut.md).**
