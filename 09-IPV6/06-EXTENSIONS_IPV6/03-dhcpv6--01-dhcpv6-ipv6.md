**Niveau de difficulté : Intermédiaire**

# Lab — Distinguer DHCPv6 stateful et stateless

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

## Fiche

- **Durée :** 45 à 75 minutes
- **Scénario :** Un client IOSv obtient une adresse d’un pool DHCPv6 stateful sur un LAN isolé.
- **Objectifs :**
  - configurer un serveur et un client DHCPv6 stateful sur Cisco IOSv;
  - comparer les drapeaux M/O des RA avec l’attribution d’adresse et d’options;
  - vérifier le bail et isoler une panne de signalisation DHCPv6.
- **Prérequis / matériel :** GNS3 avec deux routeurs IOSv sur un segment Ethernet partagé; vérifiez que l’image IOSv prend en charge le rôle client et les commandes DHCPv6 utilisés.

> Toutes les adresses utilisent `2001:db8::/32`, un bloc réservé aux exemples et laboratoires. Elles ne doivent pas être annoncées ou utilisées comme adressage Internet réel.

## Rappel minimal

Les Router Advertisements indiquent le comportement du client: M (managed) demande une adresse à DHCPv6; O (other) demande des options, comme DNS. DHCPv6 ne fournit pas la passerelle par défaut: elle vient des annonces routeur.

## Topologie et adressage (schéma de référence)

```text
R1 (serveur DHCPv6) G0/0 ── commutateur Ethernet ── R2 (client DHCPv6) G0/0
LAN de laboratoire : 2001:db8:10:1::/64
```

| Équipement / interface | Adresse IPv6 |
|---|---|
| R1 G0/0 — serveur / passerelle | `2001:db8:10:1::1/64` |
| R2 G0/0 — interface cliente | adresse attribuée par DHCPv6 dans `2001:db8:10:1::/64` |

R1 et R2 doivent partager le même segment L2. Utilisez uniquement des IOSv de laboratoire compatibles; VPCS n’est pas un client DHCPv6 fiable pour cette démonstration.

## Manipulations exactes

1. Ajoutez R1 serveur et R2 client à un segment Ethernet isolé dans GNS3.
2. Sur R1, créez un pool stateful, associez-le à G0/0 et annoncez le drapeau M dans les Router Advertisements.
3. Sur R2, demandez une adresse DHCPv6 sur G0/0 et vérifiez l’adresse attribuée ainsi que le binding du serveur.
4. Pour comparer le mode stateless, retirez le drapeau M, activez O et ajoutez une option d’information (par exemple DNS de documentation); relevez que l’adresse reste SLAAC et que les options proviennent du pool.
5. Retirez temporairement l’association du pool ou le drapeau M, observez l’effet, puis restaurez l’état stateful initial.

## Mise en œuvre

```text
configure terminal
ipv6 unicast-routing
ipv6 dhcp pool LAB-V6
 address prefix 2001:db8:10:1::/64
 dns-server 2001:db8:10:1::53
exit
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

Sur R2, demandez le bail stateful :

```text
R2# configure terminal
R2(config)# interface GigabitEthernet0/0
R2(config-if)# ipv6 address dhcp
R2(config-if)# no shutdown
R2(config-if)# end
R2# show ipv6 interface brief
```

Pour un essai stateless, retirez le drapeau M sur R1 et conservez O; sur R2, remplacez `ipv6 address dhcp` par `ipv6 address autoconfig`. Le client forme alors son adresse via SLAAC et demande seulement les options DHCPv6. La prise en charge du client DHCPv6 dépend de l’image IOSv.

## Vérification et résultats attendus

```text
R1# show ipv6 dhcp pool
R1# show ipv6 dhcp binding
R1# show ipv6 interface GigabitEthernet0/0
R2# show ipv6 interface brief
R2# show ipv6 neighbors
R2# ping 2001:db8:10:1::1
```

En mode stateful, R2 obtient une adresse globale du préfixe `2001:db8:10:1::/64`, R1 affiche un binding et le ping de R2 vers `2001:db8:10:1::1` répond. Le client peut aussi conserver une adresse link-local; elle n’est pas le bail global. Le DNS de documentation est seulement une valeur d’option, aucun serveur externe n’est utilisé.

## Panne contrôlée

Sur R1, retirez temporairement `ipv6 nd managed-config-flag` de G0/0, puis renouvelez l’adresse/le processus client sur R2 et relevez l’absence de nouveau bail stateful. Restaurez le drapeau, réinitialisez l’interface cliente R2 ou le processus DHCPv6 selon la prise en charge de l’image, puis confirmez l’adresse et le binding. Pour nettoyer, retirez l’association `ipv6 dhcp server LAB-V6`, le pool et les lignes de configuration de test.

## À rendre

- schéma du LAN, tableau stateful/stateless et adresses avant/après;
- commandes saisies sur R1 et R2;
- preuves `show ipv6 dhcp pool`, `show ipv6 dhcp binding` et état IPv6 du client;
- comparaison avant, pendant et après la panne, sans secret ni adresse de réseau réel.

## Atelier GNS3 IOSv — Manipulation ciblée

- **Scénario :** Un client IOSv obtient une adresse d’un pool DHCPv6 stateful sur un LAN isolé.
- **Topologie / préparation :** GNS3 : reliez IOSv R1 serveur et R2 client au même segment. Sur R1 créez `ipv6 dhcp pool LABV6`, `address prefix 2001:db8:10:1::/64`; sur G0/0 configurez `ipv6 address 2001:db8:10:1::1/64`, `ipv6 nd managed-config-flag`, `ipv6 dhcp server LABV6`. Sur R2 interface client `ipv6 address dhcp`, `no shutdown`; vérifiez d’abord que l’image accepte la syntaxe.
- **Vérification / résultat attendu :** R2 obtient une adresse du pool; contrôlez `show ipv6 interface brief`, `show ipv6 dhcp binding` sur R1 et ping passerelle. Si non, vérifiez pool/M-flag/segment/support IOS. Reset par retrait de l’association, pool et `ipv6 address dhcp`. Contrôlez avec `show ipv6 interface brief`, `show ipv6 route`, `show ipv6 neighbors` et, pour OSPFv3, `show ipv6 ospf neighbor`.
- **Dépannage / remise à zéro :** vérifiez dans l’ordre le câblage, état up/up, préfixe /64, passerelle, routage et fonctionnalité IOS ciblée. Retirez les lignes spécifiques avec `no ...` ou réinitialisez uniquement une interface de laboratoire par `default interface g0/0`; si une fonction n’est pas prise en charge par l’image, consignez la limite au lieu d’en inventer l’exécution.
