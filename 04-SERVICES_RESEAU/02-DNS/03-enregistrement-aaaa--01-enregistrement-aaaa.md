**Niveau de difficulté : Intermédiaire**

# Lab — Publier et vérifier un enregistrement DNS AAAA

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, IOSv R1 et SW1 forment le réseau Cisco; PC-A (VM Linux cliente) et DNS1 (VM Linux avec BIND 9) sont raccordés à SW1. La mission porte sur « publier et vérifier un enregistrement dns aaaa sans contacter de DNS externe ».

## Objectifs

- Publier une adresse IPv6 dans une zone DNS via un enregistrement AAAA.
- Comparer les requêtes de type A et AAAA et vérifier la connectivité IPv6.

## Prérequis

Dans GNS3, utilisez un IOSv R1, un commutateur IOSvL2 SW1, une VM Linux DNS1 avec BIND 9 et une VM cliente Linux PC-A avec `dig`. Les deux VM doivent être raccordées au réseau isolé de SW1; elles jouent uniquement les rôles de serveur et client de la maquette Cisco. Installez `bind9`/`dnsutils` sur DNS1 et `dnsutils` sur PC-A si nécessaire. N’ajoutez aucun nœud Cloud/NAT et n’envoyez aucune requête vers Internet.

## Topologie et adressage

**Maquette Cisco/GNS3 obligatoire :** reliez R1 (IOSv G0/0), SW1 (IOSvL2), PC-A et DNS1 dans un projet sans Cloud/NAT. Placez les deux VM Linux sur le même LAN de laboratoire que R1; PC-A utilise `192.0.2.10/24`, DNS1 `192.0.2.53/24` et R1 G0/0 `192.0.2.1/24`. Configurez R1 depuis sa console :

```ios
configure terminal
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 ipv6 address 2001:db8:20::1/64
 no shutdown
ipv6 unicast-routing
end
show ip interface brief
show ipv6 interface brief
```

Configurez la passerelle `192.0.2.1` sur PC-A et DNS1. Si cette fiche teste IPv6, raccordez aussi les deux VM sur le même VLAN IPv6 de documentation et configurez le préfixe indiqué ci-dessous sur R1. Le service DNS autoritaire/récursif est fourni par la VM DNS1; le routeur IOS reste le réseau Cisco de la maquette, il ne remplace pas BIND.


```text
Client 2001:db8:20::10/64 ── L2 ── DNS1 2001:db8:20::53/64
                                      web1 = 2001:db8:20::80
```

Le DNS est aussi joignable sur `192.0.2.53` pour faciliter la requête. Le nom
`web1.lab.test` doit résoudre vers `2001:db8:20::80`.

## Manipulations et configuration

1. Configurez les interfaces IPv6 dans le même segment. Sur DNS1, conservez
   également son IPv4 `192.0.2.53/24` pour les requêtes `dig`. Sur chaque
   machine Linux, remplacez `eth0` par l’interface de lab :

   ```sh
   # Sur DNS1 :
   sudo ip -6 addr add 2001:db8:20::53/64 dev eth0
   # Sur l’hôte web distinct :
   sudo ip -6 addr add 2001:db8:20::80/64 dev eth0
   ```

   N’exécutez pas les deux commandes sur la même machine, sauf si DNS1 et
   l’hôte web sont volontairement colocalisés.
2. Ajoutez à la zone `lab.test` dans `/etc/bind/db.lab.test` les entrées :

   ```dns
   web1    IN A     192.0.2.80
   web1    IN AAAA  2001:db8:20::80
   ```

   Le record A est facultatif pour ce test IPv6; s’il est conservé, configurez
   aussi `192.0.2.80` sur l’hôte web. Incrémentez le numéro de série SOA.
3. Vérifiez et rechargez :

   ```sh
   sudo named-checkzone lab.test /etc/bind/db.lab.test
   sudo systemctl reload bind9
   ```

4. Interrogez et testez depuis le client :

   ```sh
   dig @192.0.2.53 web1.lab.test A
   dig @192.0.2.53 web1.lab.test AAAA
   ping -6 -c 3 2001:db8:20::80
   ```

## Vérification et résultats attendus

La requête AAAA retourne `2001:db8:20::80`; la requête A ne retourne une IPv4
que si le record A facultatif a été configuré. Le ping IPv6 réussit sur le
même segment. DNS ne configure pas automatiquement l’adresse IPv6 de l’hôte.

## Dépannage

Validez la syntaxe et le numéro de série, puis distinguez un échec DNS d’un
échec de connectivité IPv6 : `dig` teste la zone, `ip -6 addr` confirme
l’adresse de l’hôte et `ip -6 neigh` affiche les voisins IPv6. Vérifiez aussi
les règles de pare-feu ICMPv6.

## Livrable

Remettez la zone modifiée, les sorties des requêtes A/AAAA et du ping, et
expliquez la différence entre un enregistrement AAAA et l’attribution d’une
adresse IPv6 sur l’interface.

## Complément pratique Cisco IOSv / GNS3 — IPv6 et entrée locale

1. Dans un projet GNS3 isolé, reliez un IOSv R1 à PC-A (VPCS). Configurez le même LAN IPv6 de documentation `2001:db8:20::/64`.
2. Sur R1 :
   ```ios
   configure terminal
   ipv6 unicast-routing
   interface g0/0
    ipv6 address 2001:db8:20::1/64
    no shutdown
   interface loopback0
    ipv6 address 2001:db8:20::80/128
   ipv6 host web6.lab.test 2001:db8:20::80
   end
   ```
3. Sur VPCS, saisissez `ip 2001:db8:20::10/64 2001:db8:20::1`; vérifiez `show ipv6` (ou `show ip`, selon la version), puis `ping 2001:db8:20::80`.
4. Sur R1, utilisez `show hosts` et `show ipv6 interface brief`.

**Attendu :** la route IPv6 locale est joignable et la table de noms IOS contient l'association IPv6 si `ipv6 host` est prise en charge. La configuration d'un AAAA dans une véritable zone DNS et le service d'une réponse AAAA par `ip dns server` varient selon l'image; ne présentez pas `ipv6 host` comme preuve d'un enregistrement AAAA sur le fil.

**Dépannage / remise :** distinguez la connectivité (préfixe, passerelle, `show ipv6 interface brief`) de la résolution; vérifiez `ipv6 host ?` et `show hosts`. Retirez l'entrée avec `no ipv6 host web6.lab.test`, ou restaurez un snapshot GNS3.
