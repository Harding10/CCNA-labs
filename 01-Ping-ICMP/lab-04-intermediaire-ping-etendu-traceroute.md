# Lab 04 — Ping étendu et traceroute

<div align="center">

<img src="https://img.shields.io/badge/LAB-04-2563EB?style=for-the-badge" alt="Lab 04">
<img src="https://img.shields.io/badge/NIVEAU-INTERMÉDIAIRE-D97706?style=for-the-badge" alt="Niveau intermédiaire">
<img src="https://img.shields.io/badge/OUTILS-PING%20%26%20TRACEROUTE-7C3AED?style=for-the-badge" alt="Outils">

</div>

## 01 — Objectif

Dans ce laboratoire, nous allons utiliser les commandes `ping` et `traceroute` pour analyser la connectivité entre deux réseaux locaux reliés par trois routeurs Cisco.

Nous allons également apprendre à utiliser une adresse IP source spécifique pour effectuer des tests depuis un routeur.

À la fin du laboratoire, nous serons capables de vérifier la connectivité, d'identifier le chemin emprunté par les paquets et de comprendre les problèmes liés au routage retour.

## 02 — Compétences visées

À la fin de ce laboratoire, vous serez capable de :

- Utiliser la commande `ping` pour tester une connectivité distante.
- Effectuer un ping avec une adresse IP source spécifique.
- Utiliser `traceroute` sur un routeur Cisco.
- Utiliser `trace` sur un terminal VPCS.
- Identifier les routeurs traversés par un paquet.
- Interpréter les réponses ICMP.
- Comprendre l'importance des routes aller-retour.
- Diagnostiquer un problème de connectivité.

## 03 — Scénario professionnel

Vous êtes technicien réseau dans une entreprise qui possède deux réseaux locaux séparés par trois routeurs Cisco.

Le réseau informatique du premier site doit communiquer avec celui du second site.

Un premier test effectué depuis un ordinateur confirme que les deux réseaux communiquent.

Cependant, certains tests effectués directement depuis le routeur R1 donnent des résultats différents.

Votre mission consiste à :

1. Vérifier la connectivité entre les deux réseaux.
2. Identifier le chemin emprunté par les paquets.
3. Comparer les tests effectués depuis un PC et depuis un routeur.
4. Comprendre le rôle de l'adresse IP source.
5. Identifier et corriger un éventuel problème de routage retour.

## 04 — Topologie réseau

![Topologie du laboratoire](../image/01-Ping-ICMP/lab-04-intermediaire-ping-etendu-traceroute/image.png)

### Description des connexions

- PC-1 est connecté à SW-1.
- SW-1 est connecté à R1.
- R1 est connecté à R2.
- R2 est connecté à R3.
- R3 est connecté à SW-3.
- SW-3 est connecté à PC-3.

Les trois routeurs assurent le transfert des paquets entre les deux réseaux locaux.

## 05 — Plan d'adressage IP

| Équipement | Interface | Adresse IP | Réseau |
|---|---|---|---|
| R1 | FastEthernet0/0 | 192.0.2.1/24 | LAN A |
| R1 | GigabitEthernet1/0 | 10.0.12.1/30 | Liaison R1-R2 |
| R2 | FastEthernet0/0 | 10.0.12.2/30 | Liaison R1-R2 |
| R2 | GigabitEthernet1/0 | 10.0.23.1/30 | Liaison R2-R3 |
| R3 | FastEthernet0/0 | 10.0.23.2/30 | Liaison R2-R3 |
| R3 | GigabitEthernet1/0 | 203.0.113.1/24 | LAN C |
| PC-1 | e0 | 192.0.2.10/24 | LAN A |
| PC-3 | e0 | 203.0.113.10/24 | LAN C |

### Passerelles des ordinateurs

| Machine | Adresse IP | Passerelle |
|---|---|---|
| PC-1 | 192.0.2.10/24 | 192.0.2.1 |
| PC-3 | 203.0.113.10/24 | 203.0.113.1 |

## 06 — Prérequis

Avant de commencer, vous devez :

- Savoir configurer une adresse IPv4.
- Connaître le rôle d'une passerelle par défaut.
- Savoir configurer les interfaces d'un routeur Cisco.
- Connaître les commandes de base du mode EXEC privilégié.

**Laboratoire précédent :** [Lab 03 — Ping et passerelle](lab-03-junior-ping-passerelle.md).

Les routes statiques nécessaires sont fournies dans ce laboratoire. Leur fonctionnement sera étudié plus en détail dans le dossier consacré au routage statique.

## 07 — Configuration du laboratoire

### 7.1 Configuration des commutateurs

#### SW-1

```cisco
enable
configure terminal
hostname SW-1

interface range Ethernet0/0 - 1
 switchport mode access
 no shutdown
exit

interface Ethernet0/1
 spanning-tree portfast
exit

end
write memory
```

**Explication :**

- `hostname SW-1` : définit le nom du commutateur.
- `interface range Ethernet0/0 - 1` : sélectionne les deux interfaces.
- `switchport mode access` : configure les interfaces en mode access.
- `no shutdown` : active les interfaces.
- `spanning-tree portfast` : accélère le passage en état forwarding sur le port connecté au PC.

Appliquez la même configuration sur SW-3 en adaptant le nom.

### 7.2 Configuration de R1

```cisco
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

**Explication :**

- FastEthernet0/0 représente la connexion au LAN A.
- GigabitEthernet1/0 représente la liaison vers R2.
- `ip route` ajoute une route statique vers le LAN C.
- `10.0.12.2` représente l'adresse du prochain routeur.

### 7.3 Configuration de R2

```cisco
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

**Explication :**

R2 est le routeur intermédiaire.

Il possède deux routes statiques :

- Une route vers le LAN A via R1.
- Une route vers le LAN C via R3.

### 7.4 Configuration de R3

```cisco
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

**Explication :**

R3 possède une route statique vers le LAN A via R2.

**Particularité du laboratoire :**

R3 ne possède volontairement aucune route vers `10.0.12.0/30`.

Cette absence permettra d'étudier le comportement d'un paquet lorsque le routeur distant ne connaît pas le réseau de son adresse source.

### 7.5 Configuration des ordinateurs

#### PC-1

```bash
ip 192.0.2.10/24 192.0.2.1
save
```

#### PC-3

```bash
ip 203.0.113.10/24 203.0.113.1
save
```

## 08 — Vérification de la connectivité

Nous allons maintenant vérifier que le réseau fonctionne et observer le chemin emprunté par les paquets.

### Test 1 — Ping entre les deux réseaux

Sur PC-1 :

```bash
ping 203.0.113.10 -c 3
```

**Résultat obtenu :**

```text
84 bytes from 203.0.113.10 icmp_seq=1 ttl=61 time=59.743 ms
84 bytes from 203.0.113.10 icmp_seq=2 ttl=61 time=45.863 ms
84 bytes from 203.0.113.10 icmp_seq=3 ttl=61 time=36.748 ms
```

**Analyse :**

Les trois requêtes ICMP ont reçu une réponse.

Cela signifie que PC-1 peut communiquer avec PC-3.

La connectivité entre les deux réseaux locaux est fonctionnelle.

### Test 2 — Identifier le chemin depuis PC-1

Sur PC-1 :

```bash
trace 203.0.113.10
```

**Résultat obtenu :**

```text
trace to 203.0.113.10, 8 hops max, press Ctrl+C to stop

1   192.0.2.1   10.641 ms  9.025 ms  9.557 ms
2   10.0.12.2   40.358 ms  20.034 ms  19.984 ms
3   10.0.23.2   40.259 ms  30.101 ms  29.649 ms
4   *203.0.113.10   39.801 ms (ICMP type:3, code:3, Destination port unreachable)
```

**Analyse :**

Le chemin observé est :

```text
PC-1
 |
 v
R1 : 192.0.2.1
 |
 v
R2 : 10.0.12.2
 |
 v
R3 : 10.0.23.2
 |
 v
PC-3 : 203.0.113.10
```

Les trois premiers sauts correspondent aux routeurs traversés.

Le dernier résultat indique :

`ICMP type:3, code:3, Destination port unreachable`

Cela signifie que PC-3 a reçu une sonde UDP destinée à un port non disponible et a répondu par un message ICMP.

**À retenir :** ce résultat ne signifie pas que PC-3 est inaccessible. Le ping précédent confirme que la communication fonctionne.

### Test 3 — Traceroute depuis R1

Sur R1 :

```cisco
traceroute 203.0.113.10 source FastEthernet0/0
```

**Résultat obtenu :**

```text
Tracing the route to 203.0.113.10

1  10.0.12.2  8 msec 12 msec 8 msec
2  10.0.23.2  20 msec 24 msec 20 msec
3  203.0.113.10  40 msec 28 msec 28 msec
```

**Analyse :**

Le traceroute identifie trois sauts :

| Saut | Adresse IP | Équipement |
|---|---|---|
| 1 | 10.0.12.2 | R2 |
| 2 | 10.0.23.2 | R3 |
| 3 | 203.0.113.10 | PC-3 |

R1 utilise son interface FastEthernet0/0 comme adresse source.

Son adresse IP source est donc `192.0.2.1`.

**Pourquoi R1 ne s'affiche-t-il pas ?**

Parce que le traceroute commence à partir de R1. Il affiche les équipements traversés après son point de départ.

## 09 — Comprendre le ping avec adresse source

### 9.1 Pourquoi effectuer un ping depuis un routeur ?

Un ping depuis un ordinateur permet de vérifier la connectivité depuis le point de vue de l'utilisateur.

Un ping depuis un routeur permet notamment de tester directement l'infrastructure réseau.

Il est utile pour :

- Vérifier une liaison entre deux routeurs.
- Tester l'accessibilité d'un réseau distant.
- Identifier un problème de routage.
- Tester la connectivité en utilisant différentes adresses sources.

### 9.2 Comprendre l'adresse source

Lorsqu'un routeur envoie un paquet, celui-ci possède une adresse IP source et une adresse IP de destination.

La destination utilise l'adresse source pour envoyer sa réponse.

Sur R1, deux situations sont possibles :

**Sans adresse source imposée :**

```cisco
ping 203.0.113.1
```

R1 choisit normalement l'adresse de son interface de sortie pour construire le paquet ICMP.

Dans cette topologie, il utilise `10.0.12.1`.

**Avec une adresse source imposée :**

```cisco
ping 203.0.113.1 source FastEthernet0/0
```

R1 utilise alors `192.0.2.1` comme adresse source.

La différence est importante : R3 doit connaître le chemin de retour vers l'adresse source utilisée.

## 10 — Mise en évidence du problème de routage retour

Avant la correction, R3 ne possède pas de route vers `10.0.12.0/30`.

Cela permet de comprendre pourquoi une communication peut échouer même lorsque le paquet arrive correctement à destination.

### Situation 1 — Ping sans adresse source imposée

Sur R1 :

```cisco
ping 203.0.113.1
```

R1 utilise `10.0.12.1` comme adresse source.

R3 reçoit la requête, mais ne possède aucune route vers le réseau `10.0.12.0/30`.

Il ne peut donc pas renvoyer correctement la réponse.

### Situation 2 — Ping avec adresse source imposée

Sur R1 :

```cisco
ping 203.0.113.1 source FastEthernet0/0 repeat 5
```

R1 utilise `192.0.2.1` comme adresse source.

R3 possède déjà une route vers `192.0.2.0/24` via R2.

La réponse peut donc revenir vers R1.

### Situation 3 — Tester des paquets plus volumineux

Sur R1 :

```cisco
ping 203.0.113.1 source FastEthernet0/0 size 1400 repeat 5
```

Ce test permet de vérifier si des paquets de taille plus importante peuvent traverser le réseau.

Il peut contribuer au diagnostic des problèmes de MTU, mais ne suffit pas à lui seul à démontrer que tous les problèmes de MTU sont absents.

## 11 — Correction du problème

Pour permettre à R3 de retrouver le réseau `10.0.12.0/30`, nous allons ajouter une route statique.

Sur R3 :

```cisco
configure terminal

ip route 10.0.12.0 255.255.255.252 10.0.23.1

end
write memory
```

**Explication :**

- `10.0.12.0` : réseau de destination.
- `255.255.255.252` : masque du réseau.
- `10.0.23.1` : prochain saut, c'est-à-dire R2.

Après cette correction, R3 connaît également le chemin de retour vers l'adresse source `10.0.12.1`.

**Nouvelle vérification :**

Sur R1 :

```cisco
ping 203.0.113.1
```

Le ping doit maintenant réussir.

## 12 — Dépannage

| Symptôme | Cause possible | Vérification |
|---|---|---|
| PC-1 ne joint pas PC-3 | Route absente | `show ip route` |
| Ping depuis R1 échoue | Route retour absente | Vérifier la source et la table de routage de R3 |
| Traceroute affiche des `*` | Absence de réponse aux sondes ou problème de chemin retour | Vérifier les routes et les réponses ICMP |
| Interface inactive | Interface administrativement désactivée | `show ip interface brief` |
| PC-1 ne joint pas sa passerelle | Problème de connexion ou d'adressage | Vérifier l'IP, le masque et le câblage |

## 13 — Exercice autonome

Vous êtes maintenant chargé de diagnostiquer une panne sur cette infrastructure.

**Mission :**

1. Supprimez temporairement la route de R3 vers le LAN A.
2. Effectuez un ping depuis PC-1 vers PC-3.
3. Effectuez un ping depuis R1 vers PC-3.
4. Effectuez un ping depuis R1 avec une adresse source imposée.
5. Comparez les résultats.
6. Identifiez le problème.
7. Corrigez la configuration de R3.
8. Vérifiez à nouveau la connectivité.

**Indice :** observez attentivement l'adresse IP source utilisée par R1 et les routes disponibles sur R3.

## 14 — Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Configurer les interfaces des trois routeurs.
- [ ] Configurer les adresses IP des ordinateurs.
- [ ] Vérifier une connectivité avec `ping`.
- [ ] Identifier un chemin avec `trace`.
- [ ] Utiliser `traceroute` sur Cisco IOS.
- [ ] Effectuer un ping avec une adresse source.
- [ ] Expliquer le rôle de l'adresse source.
- [ ] Identifier une absence de route retour.
- [ ] Corriger le problème avec une route statique.

**Résultat attendu :** être capable d'utiliser les commandes ping et traceroute pour vérifier et diagnostiquer la connectivité d'une infrastructure réseau.

## 15 — À retenir

- `ping` vérifie la connectivité entre deux équipements.
- `traceroute` permet d'identifier les routeurs traversés.
- L'adresse source détermine vers quelle adresse la destination doit renvoyer sa réponse.
- Une communication IP nécessite un chemin aller et un chemin retour.
- Un message ICMP Destination Port Unreachable n'indique pas systématiquement une panne réseau.

---

**Suite :** [Lab 05 — Dépannage avancé de la connectivité](lab-05-avance-depannage-connectivite.md).