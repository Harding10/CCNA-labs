**Niveau de difficulté : Avancé**

# Lab — Déployer une route flottante IPv6

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

## Fiche

- **Durée :** 45 à 75 minutes
- **Scénario :** Le transit primaire R1–R2 doit basculer vers R1–R3–R2 si le chemin principal disparaît.
- **Objectifs :**
  - appliquer le concept IPv6 concerné sur Cisco ou un équivalent local;
  - vérifier les interfaces, les tables et la connectivité par des commandes exactes;
  - identifier le résultat attendu et isoler une panne contrôlée;
- **Prérequis / matériel :** GNS3 avec IOSv et VPCS; IOSvL2 uniquement pour les exercices de commutation qui en ont besoin. Vérifiez les commandes réellement prises en charge par l’image.

> Tous les adresses utilisent `2001:db8::/32`, un bloc réservé aux exemples et laboratoires. Elles ne doivent pas être annoncées ou utilisées comme adressage Internet réel.

## Topologie et adressage (schéma de référence)

```text
VPCS-A ─ R1 ─── primaire ─── R2 ─ VPCS-B
          └──── secours ─ R3 ─┘
```

| Équipement / interface | Adresse IPv6 |
|---|---|
| R1 G0/0 — LAN-A | `2001:db8:10:1::1/64` |
| R1 G0/1 — primaire vers R2 G0/0 | `2001:db8:12::1/64` |
| R2 G0/0 — primaire vers R1 | `2001:db8:12::2/64` |
| R1 G0/2 — secours vers R3 G0/0 | `2001:db8:13::1/64` |
| R3 G0/0 — secours vers R1 | `2001:db8:13::2/64` |
| R2 G0/1 — secours vers R3 G0/1 | `2001:db8:23::2/64` |
| R3 G0/1 — secours vers R2 | `2001:db8:23::1/64` |
| R2 G0/2 — LAN-B | `2001:db8:20::1/64` |
| VPCS-A / VPCS-B | `2001:db8:10:1::10/64` / `2001:db8:20::10/64` |

Les adresses link-local `FE80::/10` peuvent être présentes automatiquement. Elles restent locales au lien et ne remplacent pas les adresses globales de documentation ci-dessus.

## Manipulations exactes

1. Dans GNS3, ajoutez trois IOSv et deux VPCS; reliez R1–R2 par le primaire, R1–R3–R2 par le secours et les VPCS aux LAN respectifs.
2. Configurez les interfaces selon le tableau, activez `ipv6 unicast-routing` sur R1/R2/R3, puis vérifiez `show ipv6 interface brief`.
3. Configurez les passerelles VPCS et confirmez les pings locaux avant les tests distants.
4. Configurez les routes primaire et flottante, puis provoquez une panne uniquement sur R1 G0/1.
5. Relevez `show ipv6 route` et les pings avant panne, pendant la bascule et après restauration.

## Mise en œuvre

```text
! Sur R1
configure terminal
ipv6 unicast-routing
interface g0/0
 ipv6 address 2001:db8:10:1::1/64
 no shutdown
interface g0/1
 ipv6 address 2001:db8:12::1/64
 no shutdown
interface g0/2
 ipv6 address 2001:db8:13::1/64
 no shutdown
ipv6 route 2001:db8:20::/64 2001:db8:12::2 5
ipv6 route 2001:db8:20::/64 2001:db8:13::2 200
end
show ipv6 route 2001:db8:20::/64
```

```text
! Sur R2
configure terminal
ipv6 unicast-routing
interface g0/0
 ipv6 address 2001:db8:12::2/64
 no shutdown
interface g0/1
 ipv6 address 2001:db8:23::2/64
 no shutdown
interface g0/2
 ipv6 address 2001:db8:20::1/64
 no shutdown
ipv6 route 2001:db8:10:1::/64 2001:db8:12::1 5
ipv6 route 2001:db8:10:1::/64 2001:db8:23::1 200
end
```

```text
! Sur R3
configure terminal
ipv6 unicast-routing
interface g0/0
 ipv6 address 2001:db8:13::2/64
 no shutdown
interface g0/1
 ipv6 address 2001:db8:23::1/64
 no shutdown
ipv6 route 2001:db8:10:1::/64 2001:db8:13::1
ipv6 route 2001:db8:20::/64 2001:db8:23::2
end
```

Configurez VPCS-A avec `ip 2001:db8:10:1::10/64 2001:db8:10:1::1` et VPCS-B avec `ip 2001:db8:20::10/64 2001:db8:20::1`.

Supprimez la route primaire sur R1 avec `no ipv6 route 2001:db8:20::/64 2001:db8:12::2 5` puis observez la route flottante via R3. La panne physique peut également être simulée par `interface g0/1` puis `shutdown`; restaurez avec `no shutdown`.

À la fin, rétablissez le chemin primaire avant de retirer la route de secours :

```text
! R1 : restaurer le primaire puis retirer le secours
configure terminal
interface g0/1
 no shutdown
exit
ipv6 route 2001:db8:20::/64 2001:db8:12::2 5
no ipv6 route 2001:db8:20::/64 2001:db8:13::2 200
end

! R2
configure terminal
no ipv6 route 2001:db8:10:1::/64 2001:db8:12::1 5
no ipv6 route 2001:db8:10:1::/64 2001:db8:23::1 200
end

! R3
configure terminal
no ipv6 route 2001:db8:10:1::/64 2001:db8:13::1
no ipv6 route 2001:db8:20::/64 2001:db8:23::2
end
```

## Vérification et résultats attendus

```text
show ipv6 interface brief
show ipv6 route
show ipv6 neighbors
ping 2001:db8:10:1::1
ping 2001:db8:20::10
```

Résultats attendus : les interfaces sont `up/up`, les préfixes directement connectés apparaissent en `C`/`L`, les voisins répondent à ICMPv6 et les PC atteignent leur passerelle puis le LAN distant lorsque le routage est configuré. Toute ligne `down`, adresse absente ou route `S`/`O`/`OE2` inattendue doit être corrigée avant le test de bout en bout.

## Panne contrôlée

Retirez temporairement un élément lié au sujet — adresse secondaire, route, activation du routage ou interface — puis vérifiez la différence. Remettez exactement la commande initiale et confirmez que la connectivité revient. Si l’émulateur ne prend pas en charge une commande ou un mécanisme indiqué, notez précisément l’absence de prise en charge au lieu de substituer silencieusement IPv4.

## À rendre

- plan d’adressage complété;
- liste des commandes exécutées;
- captures ou copies de `show ipv6 interface brief`, `show ipv6 route` et `show ipv6 neighbors`;
- résultats avant panne, pendant la panne et après restauration;
- brève explication du problème observé et justification du mécanisme IPv6 utilisé.

## Atelier GNS3 IOSv — Manipulation ciblée

- **Scénario :** Le transit primaire R1–R2 doit basculer vers R1–R3–R2 si le chemin principal disparaît.
- **Topologie / préparation :** utilisez les trois routeurs IOSv et deux VPCS du tableau. La route de R1 vers LAN-B via R2 a une distance 5; la route via R3 a une distance 200. Configurez aussi les routes de retour de R2 et le routage de transit sur R3.
- **Vérification / résultat attendu :** la route primaire via `2001:db8:12::2` est active; après `shutdown` de R1 G0/1, `show ipv6 route 2001:db8:20::/64` sélectionne le next-hop `2001:db8:13::2` et le ping VPCS-A–VPCS-B répond après convergence. Restaurez avec `no shutdown`; contrôlez `show ipv6 interface brief`, `show ipv6 route` et `show ipv6 neighbors`.
- **Dépannage / remise à zéro :** vérifiez dans l’ordre le câblage, état up/up, préfixe /64, passerelle, routage et fonctionnalité IOS ciblée. Retirez les lignes spécifiques avec `no ...` ou réinitialisez uniquement une interface de laboratoire par `default interface g0/0`; si une fonction n’est pas prise en charge par l’image, consignez la limite au lieu d’en inventer l’exécution.
