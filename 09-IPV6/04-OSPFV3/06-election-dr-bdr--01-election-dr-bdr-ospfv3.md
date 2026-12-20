**Niveau de difficulté : Avancé**

# Lab — Observer l’élection DR/BDR OSPFv3

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

## Fiche

- **Durée :** 45 à 75 minutes
- **Scénario :** Les priorités d’interface choisissent un DR et un BDR déterministes sur un LAN partagé de trois routeurs.
- **Objectifs :**
  - configurer OSPFv3 sur un segment Ethernet broadcast Cisco;
  - prédire et vérifier les rôles DR, BDR et DROTHER avec les priorités IOS;
  - observer l’effet d’une panne et de la règle de non-préemption.
- **Prérequis / matériel :** GNS3 avec trois routeurs IOSv et un commutateur Ethernet intégré; vérifiez que l’image prend en charge les commandes OSPFv3 utilisées.

> Toutes les adresses utilisent `2001:db8::/32`, un bloc réservé aux exemples et laboratoires. Elles ne doivent pas être annoncées ou utilisées comme adressage Internet réel.

## Rappel minimal

Sur un réseau broadcast, OSPFv3 élit un DR et un BDR pour limiter le nombre d’adjacences. La priorité la plus élevée l’emporte; `0` rend un routeur inéligible. À priorité égale, le router ID départage. L’élection n’est pas préemptive.

## Topologie et adressage (schéma de référence)

```text
R1 G0/0 ─┐
R2 G0/0 ─┼─ commutateur Ethernet GNS3 — même segment broadcast
R3 G0/0 ─┘
```

| Équipement / interface | Adresse IPv6 |
|---|---|
| R1 G0/0 | `2001:db8:30::1/64`, router ID `1.1.1.1`, priorité 200 |
| R2 G0/0 | `2001:db8:30::2/64`, router ID `2.2.2.2`, priorité 100 |
| R3 G0/0 | `2001:db8:30::3/64`, router ID `3.3.3.3`, priorité 0 (ne peut pas devenir DR/BDR) |

Il faut un segment Ethernet partagé (type broadcast); trois liens point-à-point séparés ne déclenchent pas une élection DR/BDR. Les adresses `2001:db8::/32` sont réservées à la documentation.

## Manipulations exactes

1. Dans GNS3, créez un segment Ethernet partagé et reliez-y G0/0 des trois IOSv. Ne connectez pas le projet à un réseau externe.
2. Configurez sur chaque routeur l’adresse du tableau et un router ID unique; activez OSPFv3 area 0 et définissez la priorité indiquée sur l’interface partagée.
3. Configurez les trois routeurs et leurs priorités avant l’élection; faites monter R1 (priorité 200) en premier, puis R2 et R3. Si vous avez déjà démarré OSPF, redémarrez les nœuds du lab dans cet ordre pour une élection reproductible.
4. Relevez le rôle sur chaque interface. R1 doit être DR, R2 BDR et R3 DROTHER; confirmez les voisinages FULL.
5. Pour observer l’effet d’une panne, désactivez temporairement OSPF sur G0/0 de R1, relevez les rôles restants, puis réactivez-le et relancez l’élection sur les trois routeurs.

## Mise en œuvre

```text
R1# configure terminal
R1(config)# ipv6 unicast-routing
R1(config)# ipv6 router ospf 1
R1(config-rtr)# router-id 1.1.1.1
R1(config-rtr)# exit
R1(config)# interface GigabitEthernet0/0
R1(config-if)# ipv6 address 2001:db8:30::1/64
R1(config-if)# ipv6 ospf 1 area 0
R1(config-if)# ipv6 ospf priority 200
R1(config-if)# no shutdown
R1(config-if)# end
```
Sur R2, configurez l’adresse `2001:db8:30::2/64`, le router ID `2.2.2.2`, `ipv6 ospf 1 area 0` et la priorité `100`. Sur R3, utilisez `2001:db8:30::3/64`, le router ID `3.3.3.3`, la même area et la priorité `0`. Les trois routeurs doivent être sur le même VLAN/segment. Si les processus étaient déjà actifs, redémarrez les nœuds du lab dans l’ordre R1, R2, R3 afin que les rôles soient négociés avec les priorités prévues.

## Vérification et résultats attendus

```text
show ipv6 interface brief
show ipv6 ospf interface GigabitEthernet0/0
show ipv6 ospf neighbor
show ipv6 route ospf
```

Sur R1, G0/0 est désignée DR; sur R2, BDR; R3, priorité zéro, reste DROTHER. Chaque routeur voit ses deux voisins en état FULL. L’élection OSPF n’est pas préemptive : modifier une priorité après l’élection ne change pas immédiatement le rôle; il faut réinitialiser les processus dans le lab pour refaire l’élection.

## Panne contrôlée

Sur R1, retirer temporairement OSPF de l’interface avec `no ipv6 ospf 1 area 0`. Vérifier que les voisinages/rôles changent. Restaurer `ipv6 ospf 1 area 0` et noter que l’élection n’est pas préemptive : les rôles peuvent différer de l’état initial. Pour refaire l’expérience de façon reproductible, arrêter les nœuds puis démarrer/configurer R1, R2 et R3 dans cet ordre. Pour remettre la maquette à zéro, retirer les lignes OSPF et les adresses, ou supprimer le projet GNS3.

## À rendre

- schéma du segment partagé et tableau adresses/router IDs/priorités/rôles;
- copies de `show ipv6 ospf interface GigabitEthernet0/0` et `show ipv6 ospf neighbor` pour les trois routeurs;
- rôles observés avant, pendant et après la panne, avec une explication de la règle de non-préemption.

## Atelier GNS3 IOSv — Manipulation ciblée

- **Scénario :** Les priorités d’interface choisissent un DR et un BDR déterministes sur un LAN partagé de trois routeurs.
- **Topologie / préparation :** Dans GNS3 connectez R1/R2/R3 au même segment via le commutateur Ethernet intégré; configurez les adresses, router IDs et priorités 200/100/0 du tableau. Faites monter R1 avant R2 puis R3.
- **Vérification / résultat attendu :** Attendu R1 DR, R2 BDR, R3 DROTHER; confirmez avec `show ipv6 ospf neighbor` et `show ipv6 ospf interface GigabitEthernet0/0`. Si différent, vérifiez l’ordre de démarrage et les priorités; `no ipv6 ospf priority` remet la priorité IOS par défaut.
- **Dépannage / remise à zéro :** vérifiez dans l’ordre le câblage, état up/up, préfixe /64, passerelle, routage et fonctionnalité IOS ciblée. Retirez les lignes spécifiques avec `no ...` ou réinitialisez uniquement une interface de laboratoire par `default interface g0/0`; si une fonction n’est pas prise en charge par l’image, consignez la limite au lieu d’en inventer l’exécution.
