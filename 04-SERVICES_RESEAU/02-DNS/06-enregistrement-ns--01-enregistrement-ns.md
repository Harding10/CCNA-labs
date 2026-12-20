**Niveau de difficulté : Junior**

# Lab — Publier une délégation DNS avec des records NS

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, IOSv R1 et SW1 forment le réseau Cisco; PC-A (VM Linux cliente) et DNS1 (VM Linux avec BIND 9) sont raccordés à SW1. La mission porte sur « publier une délégation dns avec des records ns sans contacter de DNS externe ».

## Objectifs

- Identifier un record NS comme indication du serveur faisant autorité.
- Ajouter les NS et un glue record dans une zone parente.
- Vérifier la publication des données d’une délégation en maquette.

## Prérequis

Dans GNS3, utilisez un IOSv R1, un commutateur IOSvL2 SW1, une VM Linux DNS1 avec BIND 9 et une VM cliente Linux PC-A avec `dig`. Les deux VM doivent être raccordées au réseau isolé de SW1; elles jouent uniquement les rôles de serveur et client de la maquette Cisco. Installez `bind9`/`dnsutils` sur DNS1 et `dnsutils` sur PC-A si nécessaire. N’ajoutez aucun nœud Cloud/NAT et n’envoyez aucune requête vers Internet.

## Topologie et adressage

**Maquette Cisco/GNS3 obligatoire :** reliez R1 (IOSv G0/0), SW1 (IOSvL2), PC-A et DNS1 dans un projet sans Cloud/NAT. Placez les deux VM Linux sur le même LAN de laboratoire que R1; PC-A utilise `192.0.2.10/24`, DNS1 `192.0.2.53/24` et R1 G0/0 `192.0.2.1/24`. Configurez R1 depuis sa console :

```ios
configure terminal
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
show ip interface brief
```

Configurez la passerelle `192.0.2.1` sur PC-A et DNS1. Si cette fiche teste IPv6, raccordez aussi les deux VM sur le même VLAN IPv6 de documentation et configurez le préfixe indiqué ci-dessous sur R1. Le service DNS autoritaire/récursif est fourni par la VM DNS1; le routeur IOS reste le réseau Cisco de la maquette, il ne remplace pas BIND.


```text
Client ── DNS1 192.0.2.53
          zone parente lab.test
          délégation atelier.lab.test vers ns1.atelier.lab.test
          glue : ns1.atelier.lab.test = 192.0.2.54
```

## Manipulations et configuration

1. Dans `/etc/bind/named.conf.local`, déclarez les deux zones de la maquette :

   ```text
   zone "lab.test" {
       type master;
       file "/etc/bind/db.lab.test";
   };
   zone "atelier.lab.test" {
       type master;
       file "/etc/bind/db.atelier.lab.test";
   };
   ```

2. Dans `/etc/bind/db.lab.test`, ajoutez sous le SOA et les NS de la zone
   parente :

   ```dns
   atelier       IN NS  ns1.atelier.lab.test.
   ns1.atelier   IN A   192.0.2.54
   ```

   L’adresse du serveur NS est le glue record nécessaire pour trouver le
   serveur lorsque son nom est dans la zone déléguée.
3. Créez `/etc/bind/db.atelier.lab.test` :

   ```dns
   $TTL 300
   @   IN SOA ns1.atelier.lab.test. hostmaster.atelier.lab.test. (
           2026121201 3600 900 604800 300 )
       IN NS  ns1.atelier.lab.test.
   ns1 IN A   192.0.2.54
   www IN A   192.0.2.80
   ```

4. Dans ce montage à serveur unique, configurez l’adresse `192.0.2.54/24`
   comme adresse secondaire de DNS1 (par exemple avec
   `sudo ip address add 192.0.2.54/24 dev eth0`) ou utilisez une seconde
   machine BIND sur cette adresse. Vérifiez les deux zones avec `named-checkzone`, puis
   `sudo named-checkconf && sudo systemctl reload bind9`.
5. Interrogez le serveur :

   ```sh
   dig @192.0.2.53 atelier.lab.test NS
   dig @192.0.2.53 ns1.atelier.lab.test A
   dig @192.0.2.53 www.atelier.lab.test A
   ```

## Vérification et résultats attendus

Les réponses montrent `ns1.atelier.lab.test.` comme NS, son adresse de glue
`192.0.2.54` et l’adresse `192.0.2.80` de `www`. Comme ce lab configure
explicitement les zones parente et enfant sur la même machine, il vérifie les
données publiées mais ne reproduit pas fidèlement l’échange de délégation
entre deux opérateurs DNS indépendants.

## Dépannage

Vérifiez que chaque zone est déclarée et valide, que les numéros de série
augmentent et que le glue correspond à l’adresse joignable du serveur enfant.
Ne confondez pas l’enregistrement NS (nom du serveur) et le glue (adresse qui
permet de le joindre).

## Livrable

Remettez les deux zones, la configuration des zones et les trois sorties
`dig`. Identifiez les lignes NS et glue. Indiquez la limite du modèle à
serveur unique.

## Complément pratique Cisco IOSv / GNS3 — délégation et limite NS

1. Reliez R1 IOSv et PC-A (VPCS) directement dans GNS3, réseau isolé `192.0.2.0/24`. R1 G0/0 utilise `.1`; Loopback0 représente le serveur DNS enfant `.53`.
2. Configurez G0/0 (`192.0.2.1/24`, `no shutdown`), Loopback0 (`192.0.2.53/32`), puis `ip domain lookup`, `ip dns server` et `ip host ns1.lab.test 192.0.2.53` si ces fonctions existent dans l'image.
3. Sur PC-A, configurez `ip 192.0.2.10/24 192.0.2.1` et `ip dns 192.0.2.1`; testez `ping ns1.lab.test`. Sur R1, consultez `show hosts`.
4. Sur papier, indiquez la délégation DNS à vérifier sur la zone parente : `child.lab.test. NS ns1.child.lab.test.` et l'adresse de glue si elle est requise.

**Attendu et limite :** le test valide uniquement une association statique IOS nom/adresse; il ne publie ni n'interroge un RR NS et ne crée aucune délégation. Les images IOSv ne fournissent pas d'outil d'administration d'une zone autoritaire NS.

**Dépannage / remise :** vérifiez la liaison, l'adresse du VPCS, `show hosts` et `ip dns ?`. Annulez avec un snapshot ou un redémarrage sans sauvegarder; aucune requête ne doit sortir du projet GNS3.
