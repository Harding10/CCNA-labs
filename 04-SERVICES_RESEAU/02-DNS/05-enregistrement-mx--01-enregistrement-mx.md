**Niveau de difficulté : Junior**

# Lab — Publier un enregistrement DNS MX


## Scénario

Dans un segment GNS3 isolé, R1 (`192.0.2.1/24`) fournit une résolution locale à PC-A (VPCS, `192.0.2.10/24`) ; la mission porte sur « publier un enregistrement dns mx sans contacter de DNS externe ».

## Objectifs

- Publier une destination de courrier avec un record MX et une préférence.
- Résoudre le nom de l’hôte mail vers une adresse IPv4.
- Distinguer la publication DNS du fonctionnement d’un serveur de messagerie.

## Prérequis

BIND 9 autoritaire pour `lab.test`, un client avec `dig` et un réseau isolé.
Ce lab ne configure ni ne contacte de service de messagerie réel.

## Topologie et adressage

```text
Client 192.0.2.10 ── L2 ── DNS1 192.0.2.53
                                  mail.lab.test = 192.0.2.25
                                  MX de lab.test = mail.lab.test, priorité 10
```

## Manipulations et configuration

1. Dans `/etc/bind/db.lab.test`, sous les enregistrements SOA et NS, ajoutez :

   ```dns
   @       IN MX  10 mail.lab.test.
   mail    IN A   192.0.2.25
   ```

   Un nom cible de MX doit être un nom d’hôte avec adresse, pas un CNAME.
2. Incrémentez le numéro de série, vérifiez puis rechargez :

   ```sh
   sudo named-checkzone lab.test /etc/bind/db.lab.test
   sudo systemctl reload bind9
   ```

3. Depuis le client, testez :

   ```sh
   dig @192.0.2.53 lab.test MX
   dig @192.0.2.53 mail.lab.test A
   ```

## Vérification et résultats attendus

La réponse MX indique `10 mail.lab.test.`; le record A de `mail.lab.test`
retourne `192.0.2.25`. La priorité numérique la plus basse est préférée
lorsqu’il existe plusieurs MX. Aucun envoi de courrier n’est attendu : le
record ne crée pas de service SMTP.

## Dépannage

Vérifiez le point final du nom cible, le record A correspondant, le numéro de
série et la réponse du bon serveur. Une adresse MX elle-même ne peut pas être
une adresse IPv4 littérale.

## Livrable

Remettez le fragment de zone, les deux résultats `dig` et une phrase qui
différencie la résolution DNS MX de la remise effective d’un message.

## Complément pratique Cisco IOSv / GNS3 — validation de la limite MX

1. Créez un IOSv R1 et un VPCS PC-A directement reliés dans un projet GNS3 isolé. G0/0 de R1 est `192.0.2.1/24`; Loopback0 représente un hôte de test `192.0.2.25/32`.
2. Configurez sur R1 l'interface et Loopback0, puis vérifiez la capacité DNS avec `ip dns ?`. Si disponible, saisissez `ip dns server` et `ip host mail.lab.test 192.0.2.25`.
3. Sur PC-A, exécutez `ip 192.0.2.10/24 192.0.2.1`, `ip dns 192.0.2.1`, puis `ping mail.lab.test`. Sur R1, consultez `show hosts`.
4. Comparez l'entrée IOS (nom/adresse) à l'enregistrement de messagerie attendu pour la zone : `lab.test. MX 10 mail.lab.test.`. Ne tentez pas de simuler une livraison de courriel.

**Attendu et limite :** la résolution locale A de `mail.lab.test` peut réussir. IOSv ne fournit pas d'éditeur de zone MX; `ip host` ne crée pas de MX et `show hosts` ne valide donc ni préférence ni enregistrement MX. L'exécution du test MX complet requiert un serveur DNS autoritaire compatible, hors des seules images IOS demandées.

**Dépannage / remise :** en cas d'échec A, vérifiez `show hosts`, l'IP du VPCS et la prise en charge `ip dns server`. Utilisez un snapshot ou redémarrez sans sauvegarder; gardez les tests confinés à la maquette.
