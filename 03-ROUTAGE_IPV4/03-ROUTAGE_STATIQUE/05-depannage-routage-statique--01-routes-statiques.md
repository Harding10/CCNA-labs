**Niveau de difficulté : Intermédiaire**

# Lab 02 — Routes statiques et route par défaut

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

## Fiche

- **Durée :** 75 à 90 minutes
- **Scénario :** trois sites d’une entreprise sont raccordés en chaîne.
  L’administrateur configure le routage statique, une route par défaut au
  site de bordure et un chemin de secours.
- **Objectifs :** installer des routes statiques IPv4, garantir le chemin
  aller et le retour, interpréter une route par défaut et tester une route
  flottante sans perdre la connectivité.
- **Prérequis / matériel :** bases IPv4, passerelle et table de routage;
  Packet Tracer ou trois routeurs IOS/IOSv, deux commutateurs et deux PC.
  Adapter `g0/0`/`g0/1`/`g0/2` aux interfaces disponibles.

## Scénario et plan d’adressage

R1 est le site de bordure, R2 le site central et R3 héberge le serveur
192.168.30.10. Les liens R1–R2 et R2–R3 sont le chemin principal. Un lien R1–R3
est un secours direct; une route statique de distance administrative 5 ne
doit être utilisée qu’en cas de panne du chemin principal.

| Équipement / interface | Adresse | Rôle |
|---|---|---|
| R1 G0/0 | 192.168.10.1/24 | LAN site 1 |
| R1 G0/1 | 10.0.12.1/30 | principal vers R2 |
| R1 G0/2 | 10.0.13.1/30 | secours direct vers R3 |
| R2 G0/0 | 10.0.12.2/30 | vers R1 |
| R2 G0/1 | 10.0.23.1/30 | vers R3 |
| R2 G0/2 | 192.168.20.1/24 | LAN site 2 |
| R3 G0/0 | 10.0.23.2/30 | vers R2 |
| R3 G0/1 | 192.168.30.1/24 | LAN site 3 / serveur |
| R3 G0/2 | 10.0.13.2/30 | secours direct vers R1 |

PC1 : `192.168.10.10/24`, passerelle `192.168.10.1`. PC3/serveur :
`192.168.30.10/24`, passerelle `192.168.30.1`. Le réseau du site central
est `192.168.20.0/24`.

**Montage :** connecter R1 G0/1–R2 G0/0, R2 G0/1–R3 G0/0 et R1
G0/2–R3 G0/2. R1 G0/0, R2 G0/2 et R3 G0/1 rejoignent chacun un
commutateur/PC ou directement l’hôte du site correspondant.

## Étapes

1. Câbler les deux chemins et configurer les adresses; confirmer que chaque
   interface adjacente est `up/up`.
2. Ajouter les routes vers tous les réseaux distants, avec le chemin retour.
3. Vérifier le ping du serveur depuis chaque routeur, puis depuis PC1.
4. Sur R1, utiliser une route par défaut pointant vers R2 pour les réseaux
   distants non spécifiés; conserver une route spécifique vers le serveur
   avec son secours flottant.
5. Poser sur R1 et R3 une route flottante réciproque vers le LAN du serveur
   et le LAN de PC1. Vérifier qu’elles ne sont pas actives tant que le
   chemin principal existe.
6. Simuler l’indisponibilité du transit par R2 en coupant les deux liens
   concernés, tester le serveur, puis restaurer les liens et vérifier le
   retour au chemin principal.

## Correction complète

Configurer les interfaces selon le tableau (exemple complet R1) :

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
end
```

Configuration complète des interfaces R2 et R3, puis des routes :

```text
R2
conf t
 interface g0/0
  ip address 10.0.12.2 255.255.255.252
  no shutdown
 interface g0/1
  ip address 10.0.23.1 255.255.255.252
  no shutdown
 interface g0/2
  ip address 192.168.20.1 255.255.255.0
  no shutdown
end
```

```text
R3
conf t
 interface g0/0
  ip address 10.0.23.2 255.255.255.252
  no shutdown
 interface g0/1
  ip address 192.168.30.1 255.255.255.0
  no shutdown
 interface g0/2
  ip address 10.0.13.2 255.255.255.252
  no shutdown
end
```

Configurer PC1 en `192.168.10.10/24`, passerelle `192.168.10.1`, et le
serveur/PC3 en `192.168.30.10/24`, passerelle `192.168.30.1`. Le PC du
site central, s’il est ajouté, utilise `192.168.20.10/24` et
`192.168.20.1`. Ajouter les routes :

```text
R1
conf t
 ip route 192.168.30.0 255.255.255.0 10.0.12.2
 ip route 0.0.0.0 0.0.0.0 10.0.12.2
 ip route 192.168.30.0 255.255.255.0 10.0.13.2 5
end
```

La route par défaut dessert notamment le LAN du site central, pour lequel
R1 n’a pas de route spécifique. La route explicite vers
`192.168.30.0/24` choisit le chemin principal; sa copie à distance 5 est
le secours. Une route spécifique l’emporte sur le défaut. Pour l’installer,
IOS doit pouvoir résoudre son prochain saut `10.0.13.2`.

```text
R2
conf t
 ip route 192.168.10.0 255.255.255.0 10.0.12.1
 ip route 192.168.30.0 255.255.255.0 10.0.23.2
end

R3
conf t
 ip route 192.168.10.0 255.255.255.0 10.0.23.1
 ip route 192.168.20.0 255.255.255.0 10.0.23.1
 ip route 192.168.10.0 255.255.255.0 10.0.13.1 5
end
```

La route `192.168.10.0/24` à distance 5 sur R3 est un chemin de retour
flottant. En régime normal, R3 utilise celle via R2 (distance 1). Les
routes de secours ne basculent que si le prochain saut correspondant n’est
plus résolvable; une coupure plus loin sur le chemin peut laisser la route
statique principale installée.

## Vérification, bascule et dépannage

```text
show ip interface brief
show ip route
show ip route 192.168.30.10
show ip route 192.168.10.10
ping 10.0.12.2
ping 10.0.13.2
traceroute 192.168.30.10
```

En régime normal, R1 a une route par défaut via `10.0.12.2`, une route
spécifique vers `192.168.30.0/24` via `10.0.12.2`, et la copie flottante
vers `10.0.13.2` n’est pas active (distance 5). R3 utilise la route de
retour vers PC1 via `10.0.23.1`.

Une seule coupure de R2–R3 ne suffit pas : une route statique via R2 reste
installée tant que son prochain saut R2 est joignable, même si R2 ne peut
plus atteindre le LAN du serveur. Pour tester honnêtement la limite des
routes statiques simples, simuler ici l’indisponibilité du transit par R2
en coupant ses deux liens :

```text
R1# configure terminal
R1(config)# interface g0/1
R1(config-if)# shutdown
R2# configure terminal
R2(config)# interface g0/1
R2(config-if)# shutdown
```

R1 doit installer `192.168.30.0/24` via `10.0.13.2`; R3 doit installer
`192.168.10.0/24` via `10.0.13.1`. PC1 doit encore joindre
`192.168.30.10`. Restaurer les deux interfaces avec `no shutdown`; vérifier
que R1 et R3 reprennent le chemin principal par R2. Un mécanisme de suivi
(par exemple IP SLA avec tracking, selon le support IOS) serait nécessaire
pour faire basculer une route statique lorsqu’un service distant derrière
un prochain saut toujours joignable devient indisponible.

**Critères de réussite :** en régime normal, R1 et R3 installent leurs
routes principales via R2 et la copie AD 5 reste inactive; PC1 atteint
`192.168.30.10`; pendant la panne contrôlée, les routes de secours sont
installées dans les deux sens et le ping de PC1 réussit après convergence;
après restauration, les routes principales sont de nouveau choisies.
Les tests doivent inclure le retour, pas uniquement un ping lancé depuis
un routeur.

- Route non installée : vérifier l’interface et la joignabilité du prochain saut; une route statique ne teste pas automatiquement le service distant.
- Ping aller possible sans retour : vérifier les routes de retour sur R2/R3 et la passerelle du PC.
- Mauvaise route : `show ip route <adresse>` et contrôle de la distance administrative; une route plus spécifique est préférée à une route par défaut.
- Ne pas laisser les interfaces en `shutdown` après le test.

## Atelier pratique GNS3 — Lab 02 : Routes statiques et route par défaut


**Scénario :** Un mauvais next-hop ou masque statique fait échouer le ping; isolez puis corrigez l’erreur.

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
