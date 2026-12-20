**Niveau de difficulté : Intermédiaire**

# Lab 04 — Routage IPv6 statique

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

## Fiche

- **Durée :** 60 à 75 minutes
- **Scénario :** Le siège `2001:db8:10::/64` doit joindre l’agence `2001:db8:20::/64` par routes statiques explicites.
  transfert IPv6 n’est pas actif par défaut sur les routeurs; il faut
  l’activer et installer les routes de retour.
- **Objectifs :** configurer des préfixes IPv6, reconnaître les adresses
  link-local, activer le routage IPv6, ajouter des routes statiques et
  diagnostiquer une route manquante.
- **Prérequis / matériel :** GNS3 avec IOSv et VPCS; IOSvL2 uniquement pour les exercices de commutation qui en ont besoin. Vérifiez les commandes réellement prises en charge par l’image.
  routeurs à deux interfaces Ethernet, un PC par LAN; Packet Tracer ou IOSv.
  Utiliser les préfixes de documentation `2001:db8::/32` uniquement en labo.

## Scénario et plan d’adressage

Deux routeurs sont reliés par un transit. Les trois préfixes /64 sont
réservés aux LAN siège, transit et LAN agence.

| Équipement / interface | Adresse IPv6 |
|---|---|
| R1 G0/0 — LAN siège | 2001:db8:10::1/64 |
| R1 G0/1 — transit | 2001:db8:12::1/64 |
| R2 G0/0 — transit | 2001:db8:12::2/64 |
| R2 G0/1 — LAN agence | 2001:db8:20::1/64 |
| PC siège | 2001:db8:10::10/64, passerelle 2001:db8:10::1 |
| PC agence | 2001:db8:20::10/64, passerelle 2001:db8:20::1 |

Les link-local `FE80::/10` peuvent être générées automatiquement et
diffèrent selon l’image. Elles restent locales au lien et ne remplacent
pas les adresses globales de ce plan.

**Montage :** connecter R1 G0/1 directement à R2 G0/0; raccorder R1
G0/0 au PC siège et R2 G0/1 au PC agence (via commutateurs si nécessaire).
Les PC doivent utiliser les adresses globales et passerelles du tableau;
les passerelles peuvent être saisies manuellement pour éviter toute
dépendance au support SLAAC de l’émulateur.

## Étapes

1. Câbler R1–R2 et connecter un PC à chaque LAN.
2. Configurer les adresses et exécuter `ipv6 unicast-routing` sur les deux
   routeurs.
3. Ajouter sur chaque routeur une route statique vers le LAN distant via
   l’adresse globale du voisin sur le transit.
4. Vérifier interfaces, routes, voisins et ping de bout en bout.
5. Supprimer temporairement une route, constater la rupture et localiser
   le premier saut qui échoue; remettre la route.

## Correction complète

```text
R1
conf t
 ipv6 unicast-routing
 interface g0/0
  ipv6 address 2001:db8:10::1/64
  no shutdown
 interface g0/1
  ipv6 address 2001:db8:12::1/64
  no shutdown
 ipv6 route 2001:db8:20::/64 2001:db8:12::2
end
```

```text
R2
conf t
 ipv6 unicast-routing
 interface g0/0
  ipv6 address 2001:db8:12::2/64
  no shutdown
 interface g0/1
  ipv6 address 2001:db8:20::1/64
  no shutdown
 ipv6 route 2001:db8:10::/64 2001:db8:12::1
end
```

Configurer manuellement les adresses et passerelles des PC comme indiqué,
ou utiliser l’autoconfiguration seulement si elle est disponible dans
l’émulateur.

## Vérification et dépannage

```text
show ipv6 interface brief
show ipv6 route
show ipv6 neighbors
ping ipv6 2001:db8:12::2
ping ipv6 2001:db8:20::1
traceroute ipv6 2001:db8:20::10
```

La table doit contenir les préfixes directement connectés (`C`), les
adresses locales (`L`) et le LAN distant appris statiquement (`S`). Sur
une image qui ne reconnaît pas le mot-clé `ipv6` en ligne de commande,
lancer `ping` ou `traceroute` sans argument et saisir `ipv6` à l’invite
`Protocol [ip]:`, puis saisir l’adresse demandée.

Pour injecter puis corriger une panne sur R1 :

```text
conf t
no ipv6 route 2001:db8:20::/64 2001:db8:12::2
end
show ipv6 route 2001:db8:20::/64
```

La route distante disparaît de R1; le ping vers le LAN agence échoue.
Restaurer exactement avec :

```text
conf t
ipv6 route 2001:db8:20::/64 2001:db8:12::2
end
```

Vérifier après la restauration `show ipv6 route 2001:db8:20::/64`,
puis relancer le ping depuis le PC siège vers `2001:db8:20::10`.
La réponse emprunte la route de retour vers `2001:db8:10::/64` configurée
sur R2; les préfixes `2001:db8:10::/64` et `2001:db8:20::/64` ne se
recouvrent pas avec le transit.

**Critères de réussite :** les interfaces sont `up/up`, les deux routes
statiques apparaissent avec le code `S`, les deux routeurs pinguent leur
voisin de transit et les PC communiquent dans les deux sens. La suppression
de la route sur R1 coupe l’accès au LAN agence; après sa restauration, le
ping de bout en bout réussit de nouveau.

- Pas d’adresse globale : vérifier le préfixe /64 et la syntaxe d’interface.
- Transit injoignable : vérifier les deux côtés du lien, l’état `up/up` et le préfixe partagé.
- Route présente mais ping distant en échec : contrôler la route de retour sur R2, la passerelle PC et les règles ICMPv6; ne pas bloquer Neighbor Discovery.
- `show ipv6 route` vide au-delà du local : confirmer `ipv6 unicast-routing` et les commandes `ipv6 route`.

## Atelier GNS3 IOSv — Manipulation ciblée

- **Scénario :** Le siège `2001:db8:10::/64` doit joindre l’agence `2001:db8:20::/64` par routes statiques explicites.
- **Topologie / préparation :** GNS3 VPCS-A—R1—R2—VPCS-B. R1 G0/0 `2001:db8:10::1/64`, G0/1 `2001:db8:12::1/64`; R2 G0/0 `2001:db8:12::2/64`, G0/1 `2001:db8:20::1/64`. Activez IPv6 routing; routes R1 `ipv6 route 2001:db8:20::/64 2001:db8:12::2`, R2 route inverse via `2001:db8:12::1`. Adressez VPCS-A/B `...10:1::10/64` et `...20::10/64`.
- **Vérification / résultat attendu :** `show ipv6 route` montre C/L et S; ping distant fonctionne. Vérifiez route de retour/next-hop si non; retirez routes par `no ipv6 route ...`. Contrôlez avec `show ipv6 interface brief`, `show ipv6 route`, `show ipv6 neighbors` et, pour OSPFv3, `show ipv6 ospf neighbor`.
- **Dépannage / remise à zéro :** vérifiez dans l’ordre le câblage, état up/up, préfixe /64, passerelle, routage et fonctionnalité IOS ciblée. Retirez les lignes spécifiques avec `no ...` ou réinitialisez uniquement une interface de laboratoire par `default interface g0/0`; si une fonction n’est pas prise en charge par l’image, consignez la limite au lieu d’en inventer l’exécution.
