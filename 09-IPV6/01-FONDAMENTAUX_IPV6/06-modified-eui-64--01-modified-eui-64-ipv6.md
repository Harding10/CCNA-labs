**Niveau de difficulté : Intermédiaire**

# Lab — Générer une adresse modified EUI-64

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

## Fiche

- **Durée :** 45 à 75 minutes
- **Scénario :** R1 doit former un identifiant d’interface EUI-64 à partir de sa MAC pour un préfixe /64 du labo.
- **Objectifs :**
  - appliquer le concept IPv6 concerné sur Cisco ou un équivalent local;
  - vérifier les interfaces, les tables et la connectivité par des commandes exactes;
  - identifier le résultat attendu et isoler une panne contrôlée;
- **Prérequis / matériel :** GNS3 avec IOSv et VPCS; IOSvL2 uniquement pour les exercices de commutation qui en ont besoin. Vérifiez les commandes réellement prises en charge par l’image.

> Tous les adresses utilisent `2001:db8::/32`, un bloc réservé aux exemples et laboratoires. Elles ne doivent pas être annoncées ou utilisées comme adressage Internet réel.

## Topologie et adressage (schéma de référence)

```text
PC-A ─ SW1 ─ R1 ───────── R2 ─ SW2 ─ PC-B
LAN-A       link          LAN-B
2001:db8:10:1::10/64     2001:db8:20::10/64
```

| Équipement / interface | Adresse IPv6 |
|---|---|
| R1 G0/0 — LAN-A | `2001:db8:10:1::1/64` |
| R1 G0/1 — transit | `2001:db8:12::1/64` |
| R2 G0/0 — transit | `2001:db8:12::2/64` |
| R2 G0/1 — LAN-B | `2001:db8:20::1/64` |
| PC-A | `2001:db8:10:1::10/64` |
| PC-B | `2001:db8:20::10/64` |

Les adresses link-local `FE80::/10` peuvent être présentes automatiquement. Elles restent locales au lien et ne remplacent pas les adresses globales de documentation ci-dessus.

## Manipulations exactes

1. Câblez les équipements : R1 G0/0 vers SW1/PC-A, R1 G0/1 vers R2 G0/0, puis R2 G0/1 vers SW2/PC-B.
2. Configurez les adresses du tableau avec `no shutdown` et activez `ipv6 unicast-routing` sur les routeurs.
3. Configurez les passerelles des PC comme indiqué, puis réalisez les tests locaux avant les tests distants.
4. Appliquez la manipulation propre au sujet, vérifiez les sorties, puis créez et corrigez une panne précise.
5. Relevez les preuves avant et après restauration.

## Mise en œuvre

### Observation modified EUI-64
```text
interface GigabitEthernet0/0
 ipv6 address 2001:db8:10:1::1/64
 ipv6 address autoconfig
 no shutdown
end
show ipv6 interface GigabitEthernet0/0
```
La commande `ipv6 address autoconfig` est dépendante de la prise en charge SLAAC par l’équipement. Avec une interface configurée en `ipv6 address 2001:db8:10:1::/64 eui-64`, l’identifiant d’interface est construit à partir de l’adresse MAC. Comparez l’adresse générée avec le calcul manuel décrit ci-dessous.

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

- **Scénario :** R1 doit former un identifiant d’interface EUI-64 à partir de sa MAC pour un préfixe /64 du labo.
- **Topologie / préparation :** Dans GNS3, câblez VPCS-A à R1 G0/0 et configurez `interface g0/0`, `ipv6 address 2001:db8:10:1::/64 eui-64`, `no shutdown`. Observez la MAC avec `show interfaces g0/0` et l’adresse obtenue avec `show ipv6 interface g0/0`; calculez l’IID selon la leçon.
- **Commandes et étapes :** sur IOSv, saisissez les commandes de configuration de la manipulation depuis la console GNS3; activez `ipv6 unicast-routing` pour les essais de routage. Pour les labs à deux routeurs, utilisez le transit `2001:db8:12::/64`, LAN-A `2001:db8:10:1::/64` et LAN-B `2001:db8:20::/64`; adressez les interfaces correspondantes et configurez les VPCS avec `ip <adresse>/64 <passerelle>`. Les adresses `2001:db8::/32` sont réservées à la documentation.
- **Vérification / résultat attendu :** La valeur exacte dépend de la MAC IOSv; vérifiez qu’elle est dans le préfixe choisi et correspond au calcul. Si non, contrôlez la syntaxe et la MAC réelle. Reset `no ipv6 address 2001:db8:10:1::/64 eui-64`. Contrôlez avec `show ipv6 interface brief`, `show ipv6 route`, `show ipv6 neighbors` et, pour OSPFv3, `show ipv6 ospf neighbor`.
- **Dépannage / remise à zéro :** vérifiez dans l’ordre câblage, état up/up, préfixe /64, passerelle, routage et fonctionnalité IOS ciblée. Retirez les lignes spécifiques avec `no ...` ou réinitialisez uniquement une interface de laboratoire par `default interface g0/0`; si une fonction n’est pas prise en charge par l’image, consignez la limite au lieu d’en inventer l’exécution.
