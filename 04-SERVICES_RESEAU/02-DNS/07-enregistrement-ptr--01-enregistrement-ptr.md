**Niveau de difficulté : Junior**

# Lab — Résoudre une adresse IPv4 avec un enregistrement PTR


## Scénario

Dans un segment GNS3 isolé, R1 (`192.0.2.1/24`) fournit une résolution locale à PC-A (VPCS, `192.0.2.10/24`) ; la mission porte sur « résoudre une adresse ipv4 avec un enregistrement ptr sans contacter de DNS externe ».

## Objectifs

- Construire le nom inversé d’une adresse IPv4 `/24`.
- Publier puis interroger un enregistrement PTR.
- Vérifier la cohérence entre résolution directe et inverse.

## Prérequis

Serveur DNS Linux BIND 9 autoritaire et client avec `dig`, dans un réseau de
lab isolé.

## Topologie et adressage

```text
Client 192.0.2.10 ── L2 ── DNS1 192.0.2.53
                                  web1.lab.test = 192.0.2.80
                                  zone inverse 2.0.192.in-addr.arpa
```

## Manipulations et configuration

1. Dans `/etc/bind/named.conf.local`, conservez la zone directe et ajoutez :

   ```text
   zone "2.0.192.in-addr.arpa" {
       type master;
       file "/etc/bind/db.192.0.2";
   };
   ```

2. Dans la zone directe `/etc/bind/db.lab.test`, ajoutez `web1 IN A
   192.0.2.80` et incrémentez son SOA.
3. Créez `/etc/bind/db.192.0.2` :

   ```dns
   $TTL 300
   @   IN SOA ns1.lab.test. hostmaster.lab.test. (
           2026121201 3600 900 604800 300 )
       IN NS  ns1.lab.test.
   80  IN PTR web1.lab.test.
   ```

4. Validez et rechargez :

   ```sh
   sudo named-checkconf
   sudo named-checkzone lab.test /etc/bind/db.lab.test
   sudo named-checkzone 2.0.192.in-addr.arpa /etc/bind/db.192.0.2
   sudo systemctl reload bind9
   ```

5. Testez les deux sens :

   ```sh
   dig @192.0.2.53 web1.lab.test A
   dig @192.0.2.53 -x 192.0.2.80
   ```

## Vérification et résultats attendus

La résolution directe renvoie `192.0.2.80`; le reverse renvoie
`web1.lab.test.`. Dans `192.0.2.80`, les octets sont inversés pour former
`80.2.0.192.in-addr.arpa`, dans la zone `/24` `2.0.192.in-addr.arpa`.

## Dépannage

Vérifiez que la zone inverse a les octets inversés, que le record PTR n’a que
le dernier octet comme propriétaire (`80`), que les noms cibles se terminent
par un point et que les deux SOA ont un numéro de série actualisé.

## Livrable

Remettez la déclaration de zone inverse, les deux enregistrements de zone et
les sorties `dig`. Expliquez le calcul du nom inverse.

## Complément pratique Cisco IOSv / GNS3 — reverse DNS et limite PTR

1. Dans GNS3, créez R1 IOSv et PC-A (VPCS) sur un segment isolé `192.0.2.0/24`. Configurez R1 G0/0 en `192.0.2.1/24`, Loopback0 en `192.0.2.80/32`.
2. Sur R1, activez `ip domain lookup`; si l'image l'accepte, activez `ip dns server` et ajoutez `ip host web.lab.test 192.0.2.80`. Sur PC-A, entrez `ip 192.0.2.10/24 192.0.2.1` puis `ip dns 192.0.2.1`.
3. Vérifiez `ping web.lab.test` depuis le VPCS et `show hosts` sur R1. Comparez ensuite le résultat attendu d'un PTR pour `.80` à `80.2.0.192.in-addr.arpa.`.

**Attendu et limite :** le test IOS peut résoudre le nom direct A. Il ne prouve pas l'existence d'un PTR : IOS `ip host` ne publie pas de zone inverse/PTR. La maquette Cisco seule ne peut donc pas démontrer une réponse PTR sur le fil.

**Dépannage / remise :** pour l'A, vérifiez adresse/DNS VPCS, G0/0 et `show hosts`; pour le PTR, ne confondez pas absence de fonction autoritaire avec erreur de connectivité. Utilisez un snapshot ou redémarrez R1 sans sauvegarder.
