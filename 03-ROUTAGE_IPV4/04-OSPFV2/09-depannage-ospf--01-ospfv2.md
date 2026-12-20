**Niveau de difficulté : Avancé**

# Lab 03 — OSPFv2 à zone unique

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

## Fiche

- **Durée :** 90 minutes
- **Scénario :** trois routeurs relient les LAN de trois sites par une
  topologie redondante. OSPFv2 diffuse les routes, choisit le chemin de coût
  minimal et permet de diagnostiquer une adjacence manquante.
- **Objectifs :** configurer OSPFv2 avec la syntaxe IOS classique (`router
  ospf`, `network`, wildcard); former des voisinages en zone 0; annoncer les
  LAN sans y établir de voisinage; vérifier routes et coûts.
- **Prérequis / matériel :** IPv4, masques et notions de routage; trois
  routeurs IOS/IOSv avec trois interfaces Ethernet chacun, éventuellement un
  hôte par LAN. Les noms d’interfaces peuvent être adaptés.

## Scénario et plan d’adressage

Les trois routeurs forment un triangle; chaque routeur possède un LAN.
Toutes les interfaces participant à OSPF sont en zone backbone `0`.
Les router-id sont uniques et ne dépendent pas de l’adresse d’une interface.

| Routeur | LAN G0/0 | R1–R2 | R1–R3 | R2–R3 | Router ID |
|---|---|---|---|---|---|
| R1 | 192.168.10.1/24 | 10.0.12.1/30 | 10.0.13.1/30 | — | 1.1.1.1 |
| R2 | 192.168.20.1/24 | 10.0.12.2/30 | — | 10.0.23.1/30 | 2.2.2.2 |
| R3 | 192.168.30.1/24 | — | 10.0.13.2/30 | 10.0.23.2/30 | 3.3.3.3 |

Interfaces : les liens R1–R2 utilisent G0/1; R1–R3, G0/2; R2–R3, G0/2
sur R2 et G0/2 sur R3. R3 G0/1 est reliée à R1. Un hôte éventuel dans
chaque LAN utilise l’adresse `.1` comme passerelle.

Adresses d’hôtes facultatives : PC1 `192.168.10.10/24`, PC2
`192.168.20.10/24`, PC3 `192.168.30.10/24`, chacun avec la passerelle
`.1` de son LAN.

**Montage :** connecter R1 G0/1–R2 G0/1, R1 G0/2–R3 G0/1 et R2
G0/2–R3 G0/2. Les interfaces G0/0 rejoignent les LAN locaux; les PC sont
facultatifs, car les tests de routage peuvent être lancés depuis les
routeurs.

## Étapes

1. Câbler et configurer toutes les interfaces du tableau; vérifier l’état
   `up/up` et le ping des voisins directement connectés.
2. Configurer un processus OSPF de numéro 1, un router-id unique, une zone
   unique (0) et des annonces `network` avec masques wildcard.
3. Mettre les interfaces LAN en passif : leurs préfixes sont annoncés, mais
   elles n’envoient pas de Hello OSPF.
4. Vérifier les trois adjacences, les routes `O` et les pings entre LAN.
5. Augmenter le coût du lien direct R1–R3; constater que R1 atteint le LAN
   de R3 via R2.
6. Faire correspondre la zone de R1–R3 à 1 sur R1 seulement, relever les
   symptômes, puis restaurer la zone 0 des deux côtés.

## Correction complète

Configurer les adresses de chaque routeur :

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
 router ospf 1
  router-id 1.1.1.1
  passive-interface default
  no passive-interface g0/1
  no passive-interface g0/2
  network 192.168.10.0 0.0.0.255 area 0
  network 10.0.12.0 0.0.0.3 area 0
  network 10.0.13.0 0.0.0.3 area 0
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
 router ospf 1
  router-id 2.2.2.2
  passive-interface default
  no passive-interface g0/1
  no passive-interface g0/2
  network 192.168.20.0 0.0.0.255 area 0
  network 10.0.12.0 0.0.0.3 area 0
  network 10.0.23.0 0.0.0.3 area 0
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
 router ospf 1
  router-id 3.3.3.3
  passive-interface default
  no passive-interface g0/1
  no passive-interface g0/2
  network 192.168.30.0 0.0.0.255 area 0
  network 10.0.13.0 0.0.0.3 area 0
  network 10.0.23.0 0.0.0.3 area 0
end
```

`network adresse wildcard area 0` active OSPF sur les interfaces dont
l’adresse correspond au motif et annonce leurs réseaux. Wildcard
`0.0.0.255` correspond à un /24; `0.0.0.3` à un /30. Le processus OSPF
est local au routeur : les numéros `1` n’ont pas à être identiques, mais
ils le sont ici pour lisibilité.

## Vérification et manipulation

```text
show ip interface brief
show ip ospf neighbor
show ip ospf interface brief
show ip route ospf
show ip route 192.168.30.0
ping 192.168.30.1
traceroute 192.168.30.1
```

Chaque routeur doit voir deux voisins en état `FULL` (sur les deux liens
transit). Les LAN distants figurent dans la table avec le code `O`; les
interfaces passives annoncent les LAN sans voisinage. Depuis R1, le chemin
normal vers `192.168.30.0/24` est le lien direct R1–R3.

Pour tester le coût sur R1 :

```text
conf t
 interface g0/2
  ip ospf cost 100
end
show ip route 192.168.30.0
```

La route vers le LAN de R3 doit alors passer via R2 (prochain saut
`10.0.12.2`); restaurer avec `interface g0/2` puis `no ip ospf cost`.

Panne contrôlée de zone, sur R1 seulement :

```text
R1# configure terminal
R1(config)# router ospf 1
R1(config-router)# no network 10.0.13.0 0.0.0.3 area 0
R1(config-router)# network 10.0.13.0 0.0.0.3 area 1
R1(config-router)# end
R1# show ip ospf neighbor
R1# show ip route 192.168.30.0
```

L’adjacence directe à R3 tombe car les deux extrémités du lien sont dans
des zones différentes; le LAN de R3 reste joignable via R2. Corriger R1 :

```text
R1# configure terminal
R1(config)# router ospf 1
R1(config-router)# no network 10.0.13.0 0.0.0.3 area 1
R1(config-router)# network 10.0.13.0 0.0.0.3 area 0
R1(config-router)# end
```

**Critères de réussite :** chaque routeur a deux voisins `FULL` en
nominal; les trois LAN sont joignables dans les deux sens et les LAN
distants sont marqués `O`; le coût 100 sur le lien R1–R3 fait choisir le
chemin via R2; lors de la panne de zone, seul le voisinage direct concerné
disparaît tandis que le chemin alternatif fonctionne; après correction,
les deux adjacences de R1 sont `FULL` de nouveau. Rétablir le coût par
défaut (`no ip ospf cost`) et confirmer l’état nominal.

## Dépannage

- Aucun voisin : vérifier `up/up`, ping du voisin directement connecté, masque /30, wildcard, interface non passive, même zone, timers et type de réseau compatibles.
- Router-id modifié mais non pris en compte : après configuration, utiliser `clear ip ospf process` (confirmer l’invite) ou redémarrer le processus; la remise à zéro interrompt brièvement les adjacences.
- Routes O absentes malgré un voisin `FULL` : vérifier l’annonce `network` du LAN et que cette interface n’est pas arrêtée.
- Route inattendue : vérifier `show ip ospf interface`, les coûts et `show ip route <préfixe>`.

## Atelier pratique GNS3 — Lab 03 — OSPFv2 à zone unique


**Scénario :** Diagnostiquez une adjacency OSPF qui ne monte plus après une panne contrôlée d’aire, puis restaurez le voisinage.

### Topologie et mise en place

1. Reliez R1 et R2 en `10.0.12.0/30`, configurez OSPF aire 0 sur les deux; vérifiez FULL avant panne.
2. Modifiez volontairement l’aire de R2 sur le transit vers 1; observez les symptômes, puis remettez aire 0.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 10.0.12.1 255.255.255.252
R1(config-if)# no shutdown
R1(config)# router ospf 1
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 10.0.12.0 0.0.0.3 area 0
R2(config)# interface gi0/0
R2(config-if)# ip address 10.0.12.2 255.255.255.252
R2(config-if)# no shutdown
R2(config)# router ospf 1
R2(config-router)# router-id 2.2.2.2
R2(config-router)# network 10.0.12.0 0.0.0.3 area 0
! Panne contrôlée ensuite, sur R2 seulement :
R2(config)# router ospf 1
R2(config-router)# network 10.0.12.0 0.0.0.3 area 1
```

Au départ `show ip ospf neighbor` est FULL; pendant l’écart d’aire, voisinage/route distante disparaît ou reste non FULL avec logs explicites. Après restauration area 0, l’adjacence revient FULL.

### Dépannage et remise à zéro

Inspectez `show ip ospf interface`, `show ip protocols` et `show logging`; restaurez `network 10.0.12.0 0.0.0.3 area 0` sur R2, vérifiez routes puis supprimez le processus de test.
