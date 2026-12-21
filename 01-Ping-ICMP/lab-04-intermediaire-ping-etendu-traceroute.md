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

![alt text](../image/01-Ping-ICMP/lab-04-intermediaire-ping-etendu-traceroute/image.png)

Détail des ports : PC-1 sur `SW-1 e0/1`, `SW-1 e0/0` vers `R1 f0/0`. `R1 g1/0` vers `R2 f0/0`. `R2 g1/0` vers `R3 f0/0`. `R3 g1/0` vers `SW-3 e0/0`, PC-3 sur `SW-3 e0/1`.

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` (LAN A) |
| R1 | g1/0 | `10.0.12.1/30` |
| R2 | f0/0 | `10.0.12.2/30` |
| R2 | g1/0 | `10.0.23.1/30` |
| R3 | f0/0 | `10.0.23.2/30` |
| R3 | g1/0 | `203.0.113.1/24` (LAN C) |
| PC-1 | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-3 | e0 | `203.0.113.10/24`, passerelle `203.0.113.1` |

## Prérequis

[Lab 03](lab-03-junior-ping-passerelle.md). Les routes statiques sont données : elles seront expliquées dans le dossier Routage statique.

## Configuration

### SW-1 et SW-3

```text
enable
configure terminal
hostname SW-1
interface range Ethernet0/0 - 1
 switchport mode access
 no shutdown
exit
interface Ethernet0/1
 spanning-tree portfast
end
write memory
```

Même configuration sur SW-3, en remplaçant le nom par `SW-3`.

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet1/0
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
interface FastEthernet0/0
 ip address 10.0.12.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet1/0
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
interface FastEthernet0/0
 ip address 10.0.23.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet1/0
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
![alt text](../image/01-Ping-ICMP/lab-04-intermediaire-ping-etendu-traceroute/2-image.png)
2. `PC-1> trace 203.0.113.10` : quatre sauts, `192.0.2.1`, `10.0.12.2`, `10.0.23.2`, puis `203.0.113.10`.
![alt text](../image/01-Ping-ICMP/lab-04-intermediaire-ping-etendu-traceroute/3-image.png)
3. Sur R1 : `traceroute 203.0.113.10 source FastEthernet0/0` : trois sauts, `10.0.12.2`, `10.0.23.2`, puis `203.0.113.10` (R1 ne s'affiche pas lui-même).
![alt text](../image/01-Ping-ICMP/lab-04-intermediaire-ping-etendu-traceroute/4-image.png)


## Pourquoi un ping de R1 peut échouer

### Pourquoi pinger depuis un routeur ?
Un `ping` depuis un PC te dit seulement si l'utilisateur final a du réseau. Un `ping` depuis un routeur (comme `R1`) sert à **diagnostiquer l'infrastructure elle-même** :
- **Isoler le tronçon en panne** : vérifier séparément `R1 → R2`, `R2 → R3` ou l'accès à un LAN distant sans dépendre d'un PC.
- **Contrôler la symétrie des routes** : un routeur possède plusieurs interfaces (LAN et WAN) ; l'option `source` permet de vérifier si la destination sait renvoyer la réponse vers chaque sous-réseau.
- **Tester la taille de paquet (MTU)** : avec `size 1400`, tu vérifies qu'un paquet plus gros traverse les liens sans être jeté.

### Comprendre l'adresse source
Quand un routeur envoie un `ping`, il doit mettre une **adresse IP source** (l'expéditeur) dans le paquet. La cible répond **toujours** à cette adresse source.
- **Sans `source`** : tu ne précises pas l'interface d'envoi. Par défaut, `R1` utilise l'adresse de sa patte de sortie (`GigabitEthernet1/0` → `10.0.12.1`).
- **Avec `source`** : tu forces `R1` à utiliser l'adresse d'une autre interface (par exemple `FastEthernet0/0` → `192.0.2.1`).

### Tests sur R1 (avant correction)
1. **`ping 203.0.113.1` (sans `source`) → Échec**  
   `R1` part avec la source `10.0.12.1`. `R3` reçoit bien le ping, mais ne sait pas renvoyer la réponse car `10.0.12.0/30` est absent de sa table de routage (sa route `192.0.2.0/24` ne couvre pas ce lien).
2. **`ping 203.0.113.1 source FastEthernet0/0 repeat 5` → Succès**  
   `R1` force la source `192.0.2.1`. `R3` connaît `192.0.2.0/24` via `10.0.23.1`, donc la réponse revient.
3. **`ping 203.0.113.1 source FastEthernet0/0 size 1400 repeat 5` → Succès**  
   Même test avec des paquets de `1400` octets pour vérifier qu'un datagramme plus grand passe aussi sans blocage lié à la taille/MTU.

### Correction sur R3
```cisco
configure terminal
ip route 10.0.12.0 255.255.255.252 10.0.23.1
end
write memory



Sur R1 : `ping 203.0.113.1`. Cette fois il répond. Un `traceroute 203.0.113.10` sans `source` va maintenant jusqu'au bout lui aussi : avant la correction, il affichait des `*` à partir du saut de R3, pour la même raison que le ping.

**Règle à retenir :** pour qu'un ping aboutisse, il faut une route à l'aller **et** une route au retour vers l'adresse source.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `ping` PC-1 vers PC-3 échoue | `show ip route` sur R1, R2 et R3 : chaque routeur a-t-il la route vers le LAN opposé ? |
| `traceroute` s'arrête sur des `*` | Le dernier routeur affiché a-t-il une route pour renvoyer sa réponse vers `192.0.2.10` ? |

**Suite : [lab 05](lab-05-avance-depannage-connectivite.md).**
