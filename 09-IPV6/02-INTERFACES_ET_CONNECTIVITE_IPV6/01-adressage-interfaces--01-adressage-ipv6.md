**Niveau de difficulté : Junior**

# Lab 05 — Configurer IPv6 et observer la découverte de voisins

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

## Parcours

- **Difficulté principale :** Débutant +
- **Durée principale :** 60 min
- **Extension pratique :** Intermédiaire — 25 min
- **Prérequis :** Labs 01 et 04 ; interface, préfixe et passerelle.

## Mission

Configurez deux LAN IPv6 sur un routeur, vérifiez l'accès local et routé, puis provoquez une panne de routage. Utilisez les tables de routes/voisins et la capture pour expliquer les symptômes par ce qu'elles montrent.

## Topologie et adressage (schéma de référence)

Packet Tracer : routeur à deux interfaces, deux switches et un PC de chaque côté.

```text
PC-A ─ SW-A ─ R1 G0/0       R1 G0/1 ─ SW-B ─ PC-B
2001:db8:10:1::10/64  .::1  .::1  2001:db8:10:2::10/64
```

Le préfixe `2001:db8::/32` est réservé à la documentation; ne l'utilisez pas comme adressage Internet réel. Configurez R1 (adaptez le nom des ports) :

```text
enable
configure terminal
ipv6 unicast-routing
interface GigabitEthernet0/0
 description LAN-A
 ipv6 address 2001:db8:10:1::1/64
 no shutdown
interface GigabitEthernet0/1
 description LAN-B
 ipv6 address 2001:db8:10:2::1/64
 no shutdown
end
show ipv6 interface brief
show ipv6 route
show ipv6 neighbors
```

Configurez PC-A `2001:db8:10:1::10/64`, passerelle `2001:db8:10:1::1`; PC-B `2001:db8:10:2::10/64`, passerelle `2001:db8:10:2::1`. Dans Packet Tracer : **Desktop > IP Configuration > IPv6**.

## Manipulations

1. Depuis chaque PC, pingez d'abord sa passerelle, puis l'adresse de l'autre PC (`ping` ou `ping ipv6 ...`, selon l'invite). Relevez les résultats.
2. Affichez `show ipv6 route` et `show ipv6 neighbors` après les pings. En mode Simulation, filtrez ICMPv6 et repérez Neighbor Solicitation/Advertisement. Si SLAAC est disponible, cochez l'adressage automatique et notez l'adresse/passerelle reçues; sinon gardez l'adressage statique.
3. Sur R1, désactivez temporairement `ipv6 unicast-routing` en mode configuration, testez à nouveau, puis réactivez-le. Vérifiez le rétablissement du ping.
4. Comparez une adresse globale de l'exercice et l'adresse link-local `FE80::` affichée sur l'interface. Une adresse link-local ne sert pas au routage entre les deux liens.

## Correction par observation

- R1 doit avoir les deux `/64` en état opérationnel et `show ipv6 route` doit lister les préfixes connectés.
- Les PC joignent leur passerelle puis l'autre LAN si le routage est actif et les paramètres sont corrects.
- La résolution de voisin IPv6 utilise ICMPv6 Neighbor Solicitation/Advertisement, pas ARP ni broadcast IPv4.
- SLAAC requiert des Router Advertisement; DHCPv6 peut fournir certains paramètres, mais le mécanisme de passerelle n'est pas nécessairement DHCPv6. Si le simulateur ne prend pas en charge les RA, marquez cette étape « non prise en charge » et réalisez les pings en statique.
- Une adresse link-local `FE80::/10` fonctionne uniquement sur son lien; certaines commandes doivent préciser l'interface (zone).

## Extension pratique — deux routeurs

Déplacez LAN-B derrière un R2. Sur R1 G0/1, retirez l'adresse LAN-B avec `no ipv6 address 2001:db8:10:2::1/64`, puis configurez le transit `2001:db8:10:12::1/64`; R2 G0/0=`2001:db8:10:12::2/64`, R2 G0/1=`2001:db8:10:2::1/64`. Configurez R2 avec `ipv6 unicast-routing`, ces deux adresses et `no shutdown` sur les interfaces. Ajoutez les routes :

```text
! Sur R1
ipv6 route 2001:db8:10:2::/64 2001:db8:10:12::2
! Sur R2
ipv6 route 2001:db8:10:1::/64 2001:db8:10:12::1
```

Validez avec `show ipv6 route` sur chaque routeur et un ping PC-A vers PC-B. Remettez ensuite le lien transit hors service et identifiez où le chemin disparaît; réactivez-le et vérifiez le retour du ping.

## À rendre

Plan d'adressage, commandes acceptées, sorties de routes/voisins et pings avant/pendant/après la panne. Mentionnez exactement les événements non visibles.

## Atelier GNS3 IOSv — Manipulation ciblée

- **Scénario :** Le poste du LAN doit joindre l’adresse IPv6 configurée sur son interface de passerelle.
- **Topologie / préparation :** GNS3 : reliez VPCS-A–R1 G0/0. Sur IOSv : `conf t`, `ipv6 unicast-routing`, `interface g0/0`, `ipv6 address 2001:db8:10:1::1/64`, `no shutdown`, `end`. Sur VPCS-A : `ip 2001:db8:10:1::10/64 2001:db8:10:1::1`.
- **Commandes et étapes :** sur IOSv, saisissez les commandes de configuration de la manipulation depuis la console GNS3; activez `ipv6 unicast-routing` pour les essais de routage. Pour les labs à deux routeurs, utilisez le transit `2001:db8:12::/64`, LAN-A `2001:db8:10:1::/64` et LAN-B `2001:db8:20::/64`; adressez les interfaces correspondantes et configurez les VPCS avec `ip <adresse>/64 <passerelle>`. Les adresses `2001:db8::/32` sont réservées à la documentation.
- **Vérification / résultat attendu :** `show ipv6 interface brief` affiche G0/0 up/up et ping passerelle réussit. Si non, vérifiez le port/câble et /64; reset avec `no ipv6 address 2001:db8:10:1::1/64`. Contrôlez avec `show ipv6 interface brief`, `show ipv6 route`, `show ipv6 neighbors` et, pour OSPFv3, `show ipv6 ospf neighbor`.
- **Dépannage / remise à zéro :** vérifiez dans l’ordre câblage, état up/up, préfixe /64, passerelle, routage et fonctionnalité IOS ciblée. Retirez les lignes spécifiques avec `no ...` ou réinitialisez uniquement une interface de laboratoire par `default interface g0/0`; si une fonction n’est pas prise en charge par l’image, consignez la limite au lieu d’en inventer l’exécution.
