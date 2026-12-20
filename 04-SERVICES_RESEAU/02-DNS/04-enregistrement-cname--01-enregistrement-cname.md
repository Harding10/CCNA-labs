**Niveau de difficulté : Intermédiaire**

# Lab — Créer un alias DNS avec CNAME

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, IOSv R1 et SW1 forment le réseau Cisco; PC-A (VM Linux cliente) et DNS1 (VM Linux avec BIND 9) sont raccordés à SW1. La mission porte sur « créer un alias dns avec cname sans contacter de DNS externe ».

## Objectifs

- Créer un alias canonique et vérifier sa chaîne de résolution.
- Comprendre qu’un nom CNAME ne doit pas porter en parallèle d’autres types
  de données DNS.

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
Client 192.0.2.10 ── L2 ── DNS1 192.0.2.53
                                  web1.lab.test = 192.0.2.80
                                  www.lab.test → web1.lab.test
```

## Manipulations et configuration

1. Dans `/etc/bind/db.lab.test`, conservez le SOA et NS existants, puis ajoutez :

   ```dns
   web1    IN A      192.0.2.80
   www     IN CNAME  web1.lab.test.
   ```

2. Ne créez pas de record A, MX ou autre record `www` dans cette zone.
   Incrémentez le numéro de série du SOA.
3. Vérifiez et rechargez la zone :

   ```sh
   sudo named-checkzone lab.test /etc/bind/db.lab.test
   sudo systemctl reload bind9
   ```

4. Depuis le client, exécutez :

   ```sh
   dig @192.0.2.53 www.lab.test CNAME
   dig @192.0.2.53 www.lab.test A
   dig @192.0.2.53 web1.lab.test A
   ```

## Vérification et résultats attendus

La requête CNAME montre `www.lab.test. IN CNAME web1.lab.test.`. Les requêtes
A pour `www` (résolution de l’alias) et `web1` aboutissent à `192.0.2.80`.
Selon le résolveur et la requête, la réponse peut inclure le CNAME et sa cible.

## Dépannage

Si `www` n’est pas résolu, vérifiez le point final après `web1.lab.test.`, le
numéro de série, la syntaxe de zone et l’absence d’autres enregistrements pour
`www`. Un alias CNAME ne remplace pas l’adresse A de la cible.

## Livrable

Remettez les lignes de zone et les sorties des trois commandes `dig`.
Expliquez pourquoi il faut corriger la cible `web1` plutôt que d’ajouter une
adresse A sur le nom `www`.

## Complément pratique Cisco IOSv / GNS3 — limite CNAME

1. Dans GNS3, reliez PC-A (VPCS) à R1 IOSv G0/0, sans nœud Cloud/NAT. Utilisez `192.0.2.0/24`; Loopback0 de R1 représente le serveur `192.0.2.80`.
2. Sur R1, configurez G0/0 (`192.0.2.1/24`, `no shutdown`), Loopback0 (`192.0.2.80/32`), puis :
   ```ios
   ip domain lookup
   ip dns server
   ip host web1.lab.test 192.0.2.80
   ip host www.lab.test 192.0.2.80
   end
   ```
3. Sur PC-A, lancez `ip 192.0.2.10/24 192.0.2.1`, `ip dns 192.0.2.1`, puis `ping www.lab.test`. Sur R1, lancez `show hosts`.

**Attendu et limite :** les deux noms peuvent être résolus localement vers la même IPv4; cela ne crée pas un CNAME DNS. IOS `ip host` est une association statique nom/adresse et ne permet pas de vérifier le type de ressource CNAME. La création et la validation d'un véritable CNAME nécessitent un serveur DNS autoritaire avec édition de zone, non fourni par IOSv seul.

**Dépannage / remise :** si la résolution échoue, vérifiez l'IP DNS du VPCS, `show hosts` et la disponibilité de `ip dns server` dans l'image. Supprimez les entrées avec `no ip host www.lab.test` et `no ip host web1.lab.test`, ou restaurez le snapshot.
