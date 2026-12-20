**Niveau de difficulté : Junior**

# Lab — Observer une résolution DNS récursive et autoritaire

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, IOSv R1 et SW1 forment le réseau Cisco; PC-A (VM Linux cliente) et DNS1 (VM Linux avec BIND 9) sont raccordés à SW1. La mission porte sur « observer une résolution dns récursive et autoritaire sans contacter de DNS externe ».

## Objectifs

- Distinguer client, résolveur et serveur faisant autorité.
- Interroger les enregistrements A et observer les indicateurs DNS.
- Configurer un serveur DNS autoritaire de laboratoire avec BIND 9.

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
Client 192.0.2.10/24 ── SW1 ── DNS1 192.0.2.53/24
                                      zone : lab.test
```

Le client utilise `192.0.2.53` comme DNS. `192.0.2.0/24` est un préfixe de
documentation; l’interface de test doit rester hors des réseaux de production.

## Manipulations et configuration

1. Attribuez `192.0.2.53/24` à DNS1 et `192.0.2.10/24` au client. Connectez-les
   sur le même réseau virtuel isolé.
2. Ajoutez à `/etc/bind/named.conf.local` :

   ```text
   zone "lab.test" {
       type master;
       file "/etc/bind/db.lab.test";
   };
   ```

3. Créez `/etc/bind/db.lab.test` :

   ```dns
   $TTL 300
   @   IN SOA ns1.lab.test. hostmaster.lab.test. (
           2026121201 3600 900 604800 300 )
       IN NS  ns1.lab.test.
   ns1 IN A   192.0.2.53
   www IN A   192.0.2.80
   ```

4. Confirmez que BIND accepte la zone, puis rechargez-le :

   ```sh
   sudo named-checkconf
   sudo named-checkzone lab.test /etc/bind/db.lab.test
   sudo systemctl reload bind9
   ```

5. Depuis le client, interrogez directement le serveur :

   ```sh
   dig @192.0.2.53 www.lab.test A
   dig @192.0.2.53 lab.test SOA
   dig +norecurse @192.0.2.53 www.lab.test A
   ```

## Vérification et résultats attendus

`named-checkzone` affiche `loaded serial ...` et `OK`. Les réponses DNS
contiennent `www.lab.test. 300 IN A 192.0.2.80`; le drapeau `aa` est présent
dans la réponse autoritaire. L’interrogation SOA montre le numéro de série.
La commande `dig` affiche également le serveur interrogé et le temps de
réponse.

## Dépannage

Si aucune réponse n’arrive, vérifiez l’adresse/masque de DNS1, le port UDP/TCP
53 dans le pare-feu local, l’état de `bind9`, les erreurs de syntaxe et les
points finaux des noms DNS dans le fichier de zone. Incrémentez le numéro de
série après chaque modification, puis rechargez le service.

## Livrable

Remettez les extraits de configuration, le résultat de `named-checkzone` et
les sections QUESTION/ANSWER/flags d’une requête `dig`. Expliquez le rôle du
SOA, de NS et du drapeau `aa`.

## Mise en pratique Cisco IOSv dans GNS3

> Cette maquette IOS complète l'étude des rôles DNS. IOSv n'est pas un serveur DNS autoritaire/récursif généraliste : le service `ip dns server` et les enregistrements pris en charge dépendent de l'image. Sans cette commande, l'image ne permet pas de réaliser la résolution client de ce lab.

1. Dans GNS3, créez un routeur IOSv R1, un VPCS PC-A et reliez-les directement (aucun Cloud/NAT). R1 G0/0 est le résolveur de test `192.0.2.1/24`; Loopback0 représente `192.0.2.80`.
2. Sur R1 :
   ```ios
   enable
   configure terminal
   interface g0/0
    ip address 192.0.2.1 255.255.255.0
    no shutdown
   interface loopback0
    ip address 192.0.2.80 255.255.255.255
   ip domain lookup
   ip dns server
   ip host portail.lab.test 192.0.2.80
   end
   ```
3. Sur PC-A (console VPCS), attribuez `ip 192.0.2.10/24 192.0.2.1`, puis `ip dns 192.0.2.1`.
4. Vérifiez avec `show ip` et `ping portail.lab.test` sur PC-A; sur R1, lancez `show hosts` et `show ip interface brief`.

**Résultat attendu :** le nom local correspond à `192.0.2.80`, l'interface et Loopback0 sont `up/up`, et les pings reçoivent des réponses. Cela valide une résolution locale, pas une récursion vers Internet.

**Dépannage / remise à zéro :** vérifiez d'abord le lien, `show ip` sur VPCS, puis `show hosts` sur R1. Confirmez que `ip dns server` est accepté par l'image et que l'adresse DNS du VPCS est `192.0.2.1`. Réinitialisez l'adresse DNS VPCS avec `ip dns 192.0.2.1`; repartez d'un snapshot GNS3 ou redémarrez R1 sans sauvegarder les changements. Ne connectez pas la maquette à un réseau réel.
