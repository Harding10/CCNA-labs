**Niveau de difficulté : Junior**

# Lab — Publier un enregistrement DNS MX

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, IOSv R1 et SW1 forment le réseau Cisco; PC-A (VM Linux cliente) et DNS1 (VM Linux avec BIND 9) sont raccordés à SW1. La mission porte sur « publier un enregistrement dns mx sans contacter de DNS externe ».

## Objectifs

- Publier une destination de courrier avec un record MX et une préférence.
- Résoudre le nom de l’hôte mail vers une adresse IPv4.
- Distinguer la publication DNS du fonctionnement d’un serveur de messagerie.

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
