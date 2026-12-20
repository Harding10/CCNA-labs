**Niveau de difficulté : Intermédiaire**

# Lab 01 — Lire les tables de routage

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

## Fiche

- **Niveau :** Débutant
- **Durée :** 60 à 75 minutes
- **Scénario :** une petite entreprise relie trois sites. Un technicien doit
  expliquer les routes installées et le chemin pris vers des destinations
  qui se recouvrent.
- **Objectifs :** distinguer routes connectées (`C`), locales (`L`) et
  statiques (`S`); interpréter le prochain saut et l’interface de sortie;
  appliquer la sélection du préfixe le plus long (longest prefix match).
- **Prérequis / matériel :** notions IPv4 et masque / CIDR; Packet Tracer ou
  trois routeurs IOS/IOSv avec interfaces Ethernet Gigabit; deux hôtes facultatifs.
  Les noms d’interfaces peuvent varier (`g0/0`, `e0/0`); adapter les commandes.

## Scénario et plan d’adressage

R1, R2 et R3 forment un triangle. Chaque routeur dessert un LAN. Deux
préfixes de test se recouvrent : `172.16.0.0/16` se trouve derrière R2 et
`172.16.10.0/24` derrière R3. Le /24 doit l’emporter pour une destination
dans ce sous-réseau.

| Équipement / interface | Adresse | Rôle |
|---|---|---|
| R1 G0/0 | 192.168.10.1/24 | LAN site 1 |
| R1 G0/1 | 10.0.12.1/30 | transit R1–R2 |
| R1 G0/2 | 10.0.13.1/30 | transit R1–R3 |
| R2 G0/0 | 192.168.20.1/24 | LAN site 2 |
| R2 G0/1 | 10.0.12.2/30 | transit R2–R1 |
| R2 G0/2 | 10.0.23.1/30 | transit R2–R3 |
| R2 Loopback0 | 172.16.20.1/16 | réseau de test agrégé |
| R3 G0/0 | 192.168.30.1/24 | LAN site 3 |
| R3 G0/1 | 10.0.13.2/30 | transit R3–R1 |
| R3 G0/2 | 10.0.23.2/30 | transit R3–R2 |
| R3 Loopback0 | 172.16.10.1/24 | réseau de test plus spécifique |

Les préfixes de test se recouvrent volontairement : ne pas attribuer
`172.16.10.1` à un hôte derrière R2. Les interfaces LAN et loopback sont
des réseaux distincts sur des routeurs différents; R1 choisit le /24 pour
`172.16.10.1` et le /16 pour `172.16.20.1`. Ces deux adresses de test
existent et peuvent donc également servir aux pings.

Hôtes facultatifs : PC1 `192.168.10.10/24`, passerelle `192.168.10.1`;
PC2 `192.168.20.10/24`, passerelle `192.168.20.1`; PC3
`192.168.30.10/24`, passerelle `192.168.30.1`.

**Montage :** connecter R1 G0/1–R2 G0/1, R1 G0/2–R3 G0/1 et R2
G0/2–R3 G0/2. Les trois G0/0 rejoignent chacun un commutateur et un PC
facultatif. Aucun VLAN particulier n’est requis. Les boucles de test
permettent de réaliser le laboratoire sans PC.

## Étapes

1. Construire le triangle et attribuer les adresses du tableau.
2. Activer les interfaces et vérifier les routes connectées et locales.
3. Ajouter les routes statiques ci-dessous, y compris les routes de retour.
4. Sur R1, relever la route et le prochain saut vers
   `192.168.20.10`, `192.168.30.10`, `10.0.23.2`, `172.16.20.1` et
   `172.16.10.1`. Les deux adresses de LAN nécessitent les PC facultatifs
   pour valider le ping, mais les routes se vérifient sans eux.
5. Comparer les routes vers `172.16.10.1` et `172.16.20.1`; expliquer le
   choix du /24 puis du /16.
6. Vérifier la connectivité vers les loopbacks, puis utiliser `traceroute`
   (ou `tracert` sur le poste) pour observer le chemin.

## Correction complète

Les commandes ci-dessous sont à saisir sur le routeur indiqué. `no shutdown`
est nécessaire sur chaque interface. Sur IOS, le numéro de préfixe `/n`
des loopbacks est donné ici en masque.

```text
R1
conf t
 interface g0/0
  ip address 192.168.10.1 255.255.255.0
  no shutdown
 interface g0/1
  ip address 10.0.12.1 255.255.255.252
  no shutdown
 interface g0/2
  ip address 10.0.13.1 255.255.255.252
  no shutdown
 ip route 192.168.20.0 255.255.255.0 10.0.12.2
 ip route 192.168.30.0 255.255.255.0 10.0.13.2
 ip route 172.16.0.0 255.255.0.0 10.0.12.2
 ip route 172.16.10.0 255.255.255.0 10.0.13.2
end
```

```text
R2
conf t
 interface g0/0
  ip address 192.168.20.1 255.255.255.0
  no shutdown
 interface g0/1
  ip address 10.0.12.2 255.255.255.252
  no shutdown
 interface g0/2
  ip address 10.0.23.1 255.255.255.252
  no shutdown
 interface loopback0
  ip address 172.16.20.1 255.255.0.0
 ip route 192.168.10.0 255.255.255.0 10.0.12.1
 ip route 192.168.30.0 255.255.255.0 10.0.23.2
 ip route 172.16.10.0 255.255.255.0 10.0.23.2
end
```

```text
R3
conf t
 interface g0/0
  ip address 192.168.30.1 255.255.255.0
  no shutdown
 interface g0/1
  ip address 10.0.13.2 255.255.255.252
  no shutdown
 interface g0/2
  ip address 10.0.23.2 255.255.255.252
  no shutdown
 interface loopback0
  ip address 172.16.10.1 255.255.255.0
 ip route 192.168.10.0 255.255.255.0 10.0.13.1
 ip route 192.168.20.0 255.255.255.0 10.0.23.1
 ip route 172.16.0.0 255.255.0.0 10.0.23.1
end
```

## Vérification et résultats attendus

Sur chaque routeur, examiner les interfaces et la table :

```text
show ip interface brief
show ip route
show ip route 172.16.10.1
show ip route 172.16.20.1
```

Sur R1, `show ip route 172.16.10.1` doit sélectionner `172.16.10.0/24`
via `10.0.13.2`; pour `172.16.20.1`, seul `172.16.0.0/16` correspond
et le prochain saut est `10.0.12.2`. Les routes `C` représentent les
réseaux des interfaces, les `L` leurs adresses exactes (`/32`), et les
routes `S` les réseaux distants. Tester depuis R1 :

```text
ping 10.0.12.2
ping 172.16.20.1
ping 172.16.10.1
traceroute 172.16.10.1
```

La trace vers `172.16.10.1` passe de R1 directement à R3 (`10.0.13.2`).
Depuis un LAN, les adresses de passerelle sont `.1` dans le sous-réseau
correspondant.

## Panne contrôlée, correction et réussite

Sur R1, supprimer uniquement la route /24 vers R3 :

```text
R1# configure terminal
R1(config)# no ip route 172.16.10.0 255.255.255.0 10.0.13.2
R1(config)# end
R1# show ip route 172.16.10.1
R1# traceroute 172.16.10.1
```

Le /16 via R2 devient la meilleure correspondance de R1; R2 possède encore
une route /24 vers R3, donc le ping peut toujours réussir mais le chemin
est maintenant R1–R2–R3. Corriger en restaurant la route précise :

```text
R1# configure terminal
R1(config)# ip route 172.16.10.0 255.255.255.0 10.0.13.2
R1(config)# end
```

**Critères de réussite :** les interfaces sont `up/up`; chaque routeur
montre ses routes `C` et `L`; R1 choisit `172.16.10.0/24` via R3 et
`172.16.0.0/16` via R2; les pings aux deux loopbacks réussissent; après
correction, la trace vers `172.16.10.1` reprend le chemin direct. Remettre
la configuration nominale avant de terminer.

## Dépannage

- Interface `down/down` : vérifier le câblage et l’état du port; `administratively down` signifie qu’il manque `no shutdown`.
- Route absente : vérifier le masque, le prochain saut joignable et la syntaxe de `ip route`.
- Ping du prochain saut réussi mais destination échouée : contrôler la route de retour sur le routeur distant.
- Mauvais chemin : afficher la route exacte avec `show ip route <adresse>`; la correspondance au préfixe le plus long prime sur toute route moins spécifique, quelle que soit sa distance administrative.

## Atelier pratique GNS3 — Lab 01 : Lire les tables de routage


**Scénario :** L’équipe vérifie les routes connectées et statiques installées sur R1 avant de diagnostiquer un ping distant.

### Topologie et mise en place

1. Créez `PC-A — R1 — R2 — PC-B`; R1–R2=`10.0.12.0/30` (.1/.2), LANs=`192.0.2.0/24` et `198.51.100.0/24` (.1 passerelles). VPCS : `PC-A> ip 192.0.2.10/24 192.0.2.1`; `PC-B> ip 198.51.100.10/24 198.51.100.1`.
2. Adressez `Gi0/0` LAN et `Gi0/1` transit sur chaque routeur, `no shutdown`; vérifiez les interfaces avant d’ajouter la route.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# interface gi0/1
R1(config-if)# ip address 10.0.12.1 255.255.255.252
R1(config-if)# no shutdown
R2(config)# interface gi0/0
R2(config-if)# ip address 10.0.12.2 255.255.255.252
R2(config-if)# no shutdown
R2(config)# interface gi0/1
R2(config-if)# ip address 198.51.100.1 255.255.255.0
R2(config-if)# no shutdown
R1(config)# ip route 198.51.100.0 255.255.255.0 10.0.12.2
R2(config)# ip route 192.0.2.0 255.255.255.0 10.0.12.1
```

`show ip route` montre les préfixes distants en `S`; `traceroute 198.51.100.10` sur IOS/VPCS (selon support), puis ping de PC-A à PC-B, confirment le chemin aller-retour.

### Dépannage et remise à zéro

Dépannage : confirmez `show ip interface brief`, next-hop directement joignable, masque et route retour. Inspectez `show ip route`/`show ip route <préfixe>`; retirez les statiques `no ip route ...` avant de restaurer le projet.
