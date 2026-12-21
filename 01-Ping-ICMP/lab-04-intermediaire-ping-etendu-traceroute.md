# Lab 04 — Ping étendu et traceroute

<div align="center">
  <img src="https://img.shields.io/badge/LAB-04-2563EB?style=for-the-badge" alt="Lab 04">
  <img src="https://img.shields.io/badge/NIVEAU-INTERM%C3%89DIAIRE-D97706?style=for-the-badge" alt="Niveau intermédiaire">
  <img src="https://img.shields.io/badge/OUTILS-PING%20%26%20TRACEROUTE-7C3AED?style=for-the-badge" alt="Outils ping et traceroute">
</div>

**Niveau : Intermédiaire**

## Objectif

Sur une chaîne de 3 routeurs, utiliser `ping ... source` et `traceroute`, et comprendre pourquoi un ping depuis un routeur peut échouer alors qu'un ping depuis son LAN réussit.

## Topologie

```text
PC-1 ── SW-A (e0/1)
SW-A (e0/0) ── R1 (Gi0/0)
R1 (Gi0/1) ── R2 (Gi0/0)
R2 (Gi0/1) ── R3 (Gi0/0)
R3 (Gi0/1) ── SW-C (e0/0)
SW-C (e0/1) ── PC-3
```

Détail des ports : PC-1 sur `SW-A e0/1`, `SW-A e0/0` vers `R1 Gi0/0`. `R1 Gi0/1` vers `R2 Gi0/0`. `R2 Gi0/1` vers `R3 Gi0/0`. `R3 Gi0/1` vers `SW-C e0/0`, PC-3 sur `SW-C e0/1`.

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `192.0.2.1/24` (LAN A) |
| R1 | Gi0/1 | `10.0.12.1/30` |
| R2 | Gi0/0 | `10.0.12.2/30` |
| R2 | Gi0/1 | `10.0.23.1/30` |
| R3 | Gi0/0 | `10.0.23.2/30` |
| R3 | Gi0/1 | `203.0.113.1/24` (LAN C) |
| PC-1 | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-3 | e0 | `203.0.113.10/24`, passerelle `203.0.113.1` |

## Prérequis

[Lab 03](lab-03-junior-ping-passerelle.md). Les routes statiques sont données : elles seront expliquées dans le dossier Routage statique.

## Configuration

### SW-A et SW-C

```text
enable
configure terminal
hostname SW-A
interface range Ethernet0/0 - 1
 switchport mode access
 no shutdown
exit
interface Ethernet0/1
 spanning-tree portfast
end
write memory
```

Même configuration sur SW-C, en remplaçant le nom par `SW-C`.

### R1

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet0/1
 ip address 10.0.12.1 255.255.255.252
 no shutdown
exit
ip route 203.0.113.0 255.255.255.0 10.0.12.2
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
interface GigabitEthernet0/0
 ip address 10.0.12.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet0/1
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
 ip address 10.0.23.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet0/1
 ip address 203.0.113.1 255.255.255.0
 no shutdown
exit
ip route 192.0.2.0 255.255.255.0 10.0.23.1
end
write memory
```

R3 n'a volontairement **pas** de route vers `10.0.12.0/30`.

### PC-1 et PC-3

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
PC-1> save
PC-3> ip 203.0.113.10/24 203.0.113.1
PC-3> save
```

## Vérification

1. `PC-1> ping 203.0.113.10 -c 3` répond.
2. `PC-1> trace 203.0.113.10` : quatre sauts, `192.0.2.1`, `10.0.12.2`, `10.0.23.2`, puis `203.0.113.10`.
3. Sur R1 : `traceroute 203.0.113.10 source GigabitEthernet0/0` : trois sauts, `10.0.12.2`, `10.0.23.2`, puis `203.0.113.10` (R1 ne s'affiche pas lui-même).

### Pourquoi un ping de R1 peut échouer

1. Sur R1 : `ping 203.0.113.1`. **Échec.** Sans source indiquée, R1 utilise l'adresse de l'interface de sortie, `10.0.12.1`. R3 reçoit le ping mais ne sait pas répondre vers `10.0.12.0/30`.
2. Sur R1 : `ping 203.0.113.1 source GigabitEthernet0/0 repeat 5`. **Succès.** La source est `192.0.2.1`, et R3 connaît ce réseau.
3. Sur R1 : `ping 203.0.113.1 source GigabitEthernet0/0 size 1400 repeat 5`. Même résultat avec des paquets plus gros.

### Corriger

Sur R3 :

```text
configure terminal
ip route 10.0.12.0 255.255.255.252 10.0.23.1
end
```

Sur R1 : `ping 203.0.113.1`. Cette fois il répond. Un `traceroute 203.0.113.10` sans `source` va maintenant jusqu'au bout lui aussi : avant la correction, il affichait des `*` à partir du saut de R3, pour la même raison que le ping.

**Règle à retenir :** pour qu'un ping aboutisse, il faut une route à l'aller **et** une route au retour vers l'adresse source.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `ping` PC-1 vers PC-3 échoue | `show ip route` sur R1, R2 et R3 : chaque routeur a-t-il la route vers le LAN opposé ? |
| `traceroute` s'arrête sur des `*` | Le dernier routeur affiché a-t-il une route pour renvoyer sa réponse vers `192.0.2.10` ? |

**Suite : [lab 05](lab-05-avance-depannage-connectivite.md).**
