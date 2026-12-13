**Niveau de difficulté : Intermédiaire**

# Lab — Distinguer DHCPv6 stateful et stateless

## Fiche

- **Durée :** 45 à 75 minutes
- **Scénario :** Un client IOSv obtient une adresse d’un pool DHCPv6 stateful sur un LAN isolé.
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

```text
configure terminal
ipv6 unicast-routing
ipv6 dhcp pool LAB-V6
 address prefix 2001:db8:10:1::/64
 dns-server 2001:4860:4860::8888
interface GigabitEthernet0/0
 ipv6 address 2001:db8:10:1::1/64
 ipv6 dhcp server LAB-V6
 ipv6 nd managed-config-flag
 ipv6 nd other-config-flag
 no shutdown
end
show ipv6 dhcp pool
show ipv6 dhcp binding
```
Pour un mode stateless, désactivez `managed-config-flag` et conservez `other-config-flag`; vérifiez la différence avec l’interface d’un client compatible.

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

- **Scénario :** Un client IOSv obtient une adresse d’un pool DHCPv6 stateful sur un LAN isolé.
- **Topologie / préparation :** GNS3 : reliez IOSv R1 serveur et R2 client au même segment. Sur R1 créez `ipv6 dhcp pool LABV6`, `address prefix 2001:db8:10:1::/64`; sur G0/0 configurez `ipv6 address 2001:db8:10:1::1/64`, `ipv6 nd managed-config-flag`, `ipv6 dhcp server LABV6`. Sur R2 interface client `ipv6 address dhcp`, `no shutdown`; vérifiez d’abord que l’image accepte la syntaxe.
- **Vérification / résultat attendu :** R2 obtient une adresse du pool; contrôlez `show ipv6 interface brief`, `show ipv6 dhcp binding` sur R1 et ping passerelle. Si non, vérifiez pool/M-flag/segment/support IOS. Reset par retrait de l’association, pool et `ipv6 address dhcp`. Contrôlez avec `show ipv6 interface brief`, `show ipv6 route`, `show ipv6 neighbors` et, pour OSPFv3, `show ipv6 ospf neighbor`.
- **Dépannage / remise à zéro :** vérifiez dans l’ordre le câblage, état up/up, préfixe /64, passerelle, routage et fonctionnalité IOS ciblée. Retirez les lignes spécifiques avec `no ...` ou réinitialisez uniquement une interface de laboratoire par `default interface g0/0`; si une fonction n’est pas prise en charge par l’image, consignez la limite au lieu d’en inventer l’exécution.
