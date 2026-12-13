**Niveau de difficulté : Junior**

# Lab — Diagnostiquer une zone DNS incorrecte


## Scénario

Dans un segment GNS3 isolé, R1 (`192.0.2.1/24`) fournit une résolution locale à PC-A (VPCS, `192.0.2.10/24`) ; la mission porte sur « diagnostiquer une zone dns incorrecte sans contacter de DNS externe ».

## Objectifs

- Repérer une erreur de syntaxe ou de données dans une zone DNS.
- Utiliser `named-checkconf`, `named-checkzone` et `dig` dans le bon ordre.
- Corriger une zone en incrémentant son numéro de série.

## Prérequis

BIND 9 déjà installé sur DNS1 et une zone `lab.test` de laboratoire. Travaillez
sur cette maquette isolée et gardez une copie du fichier initial.

## Topologie et adressage

```text
Client 192.0.2.10 ── L2 ── DNS1 192.0.2.53
                                  www.lab.test attendu : 192.0.2.80
```

## Manipulations

1. Configurez dans `/etc/bind/named.conf.local` :

   ```text
   zone "lab.test" {
       type master;
       file "/etc/bind/db.lab.test";
   };
   ```

2. Ajoutez volontairement dans la zone (après les lignes SOA et NS) une
   réponse erronée, mais syntaxiquement valide :

   ```dns
   www IN A 192.0.2.81
   ```

   Assurez-vous que l’adresse réelle attendue est `.80`. Augmentez le numéro
   de série avant de recharger.
3. Exécutez les vérifications, puis interrogez :

   ```sh
   sudo named-checkconf
   sudo named-checkzone lab.test /etc/bind/db.lab.test
   sudo systemctl reload bind9
   dig @192.0.2.53 www.lab.test A
   ```

4. Le serveur répond `.81` sans erreur de syntaxe. Corrigez la donnée en
   `.80`, incrémentez encore le numéro de série, relancez les contrôles et
   rechargez le service.
5. Répétez `dig @192.0.2.53 www.lab.test A`.

## Vérification et résultats attendus

`named-checkconf` et `named-checkzone` réussissent avant et après correction,
car `.81` est une donnée valide sur le plan syntaxique. La première requête
retourne `.81`; après correction et rechargement, elle retourne `.80`. Si
`dig` montre une ancienne réponse mise en cache, répétez avec `+norecurse`
directement vers l’autorité, ou attendez le TTL.

## Dépannage

Procédez par couches : connectivité IP vers `192.0.2.53`, écoute/pare-feu du
port 53, validité de configuration, validité de zone, numéro de série,
rechargement puis contenu de la réponse. Distinguez `NXDOMAIN`, `SERVFAIL`,
expiration et réponse valide mais incorrecte.

## Livrable

Remettez l’erreur introduite, les résultats des contrôles et les deux réponses
`dig`. Décrivez le processus de diagnostic et la raison pour laquelle un
contrôle syntaxique ne détecte pas une adresse erronée mais valide.

## Contrôle Cisco IOSv / GNS3 sans DNS externe

1. Reliez un VPCS PC-A à R1 IOSv G0/0 dans un projet isolé. Configurez G0/0 `192.0.2.1/24` et Loopback0 `192.0.2.80/32`; activez `ip domain lookup`, `ip dns server` et ajoutez `ip host test.lab.test 192.0.2.80` (si pris en charge par l'image).
2. Sur PC-A, entrez `ip 192.0.2.10/24 192.0.2.1` puis `ip dns 192.0.2.254` pour provoquer un échec contrôlé. Comparez `ping 192.0.2.80` et `ping test.lab.test`.
3. Corrigez le résolveur avec `ip dns 192.0.2.1`, puis répétez les tests. Sur R1, utilisez `show hosts`, `show ip interface brief` et `show running-config | include ip dns|ip host`.

**Attendu :** le ping par IP fonctionne avant et après correction; le nom échoue avec le DNS erroné, puis résout vers `192.0.2.80` si `ip dns server` existe sur cette image. Une panne DNS n'implique pas à elle seule une panne IP.

**Dépannage / remise :** procédez dans l'ordre lien/adressage, passerelle, DNS configuré sur VPCS, table IOS, puis disponibilité de la fonction serveur. Redémarrez sans sauvegarder ou restaurez le snapshot pour effacer la panne injectée. N'utilisez que les nœuds isolés du lab.
