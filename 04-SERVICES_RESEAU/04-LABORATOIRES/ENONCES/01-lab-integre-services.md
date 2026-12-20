**Niveau de difficulté : Avancé**

# Énoncé — Déployer DHCP, DNS et PAT dans une maquette

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans la topologie GNS3 isolée du lab, les routeurs IOS et VPCS représentent un petit réseau de services `192.0.2.0/24` ; la mission porte sur « énoncé — déployer dhcp, dns et pat dans une maquette puis de vérifier le résultat de bout en bout ».

## Objectifs

- Distribuer automatiquement les paramètres IPv4 et DNS aux clients.
- Résoudre un nom local à l’aide d’un serveur DNS de lab.
- Utiliser PAT sur IOS pour joindre un service simulé sur le réseau externe.
- Vérifier chaque couche et remettre des preuves reproductibles.

## Prérequis et sécurité

Packet Tracer ou GNS3, deux routeurs IOS, deux clients, un serveur Linux avec
BIND 9 et HTTP. Utilisez exclusivement les réseaux de documentation ci-dessous
dans un réseau virtuel isolé; ne créez pas de pont vers Internet.

Dans GNS3, utilisez deux clients Linux pour tester DNS et ouvrir la page HTTP;
VPCS peut servir à vérifier les baux et les pings, mais ne remplace pas un
navigateur Web. Dans Packet Tracer, utilisez les PC et Services intégrés.

## Topologie et adressage

```text
PC-A, PC-B — SW1 — R1 G0/0 192.0.2.1/24
                        R1 G0/1 198.51.100.1/24 — R2 G0/0 198.51.100.2/24
                                                         R2 G0/1 203.0.113.1/24
                                                         DNS/HTTP 203.0.113.53/24
```

Les clients reçoivent `.100–.199` par DHCP et utilisent la passerelle
`192.0.2.1`, le DNS `203.0.113.53` et le suffixe `lab.test`. Le serveur a
pour passerelle `203.0.113.1`; son nom `www.lab.test` pointe vers
`203.0.113.53`.

## Manipulations et configuration attendue

1. Configurez R1 et R2. Sur R1, appliquez la configuration complète suivante :

   ```text
   enable
   configure terminal
   interface GigabitEthernet0/0
    description LAN-CLIENTS
    ip address 192.0.2.1 255.255.255.0
    ip nat inside
    no shutdown
   exit
   interface GigabitEthernet0/1
    description VERS-R2
    ip address 198.51.100.1 255.255.255.0
    ip nat outside
    no shutdown
   exit
   ip route 0.0.0.0 0.0.0.0 198.51.100.2
   ip dhcp excluded-address 192.0.2.1 192.0.2.99
   ip dhcp excluded-address 192.0.2.200 192.0.2.254
   ip dhcp pool LAB-SERVICES
    network 192.0.2.0 255.255.255.0
    default-router 192.0.2.1
    dns-server 203.0.113.53
    domain-name lab.test
    lease 0 2
   exit
   ip access-list standard CLIENTS-LAB
    permit 192.0.2.0 0.0.0.255
   exit
   ip nat inside source list CLIENTS-LAB interface GigabitEthernet0/1 overload
   end
   ```

2. Configurez R2 G0/0 `198.51.100.2/24`, G0/1 `203.0.113.1/24`, et activez les
   deux interfaces. Configurez le serveur `203.0.113.53/24`, passerelle
   `203.0.113.1`.
3. Configurez BIND sur le serveur. Dans `/etc/bind/named.conf.local` :

   ```text
   zone "lab.test" {
       type master;
       file "/etc/bind/db.lab.test";
   };
   ```

   Dans `/etc/bind/db.lab.test` :

   ```dns
   $TTL 300
   @   IN SOA ns1.lab.test. hostmaster.lab.test. (
           2026121201 3600 900 604800 300 )
       IN NS ns1.lab.test.
   ns1 IN A 203.0.113.53
   www IN A 203.0.113.53
   ```

   Vérifiez avec `sudo named-checkconf` et
   `sudo named-checkzone lab.test /etc/bind/db.lab.test`, puis rechargez
   `sudo systemctl reload bind9`. Activez un HTTP de test sur le même serveur.
4. Sur le serveur Linux, créez un contenu HTTP de test et lancez le service
   sur le port 8080 :

   ```sh
   mkdir -p "$HOME/lab-web"
   printf 'Services CCNA lab OK\n' > "$HOME/lab-web/index.html"
   cd "$HOME/lab-web"
   python3 -m http.server 8080 --bind 203.0.113.53
   ```

   Dans Packet Tracer, activez plutôt **Services > HTTP**. Configurez PC-A et
   PC-B en DHCP et renouvelez leurs baux. Depuis chacun, vérifiez la passerelle,
   interrogez `www.lab.test` et ouvrez `http://www.lab.test:8080/` (port 80
   dans Packet Tracer). Dans GNS3, utilisez les clients Linux pour la requête
   DNS et HTTP.

## Vérification et critères de réussite

- `show ip dhcp binding` affiche deux adresses entre `.100` et `.199`.
- `show ip nat translations` affiche des sessions PAT après les requêtes.
- `dig @203.0.113.53 www.lab.test A` retourne `203.0.113.53`.
- Les deux clients résolvent le nom et chargent `Services CCNA lab OK`.

Enregistrez aussi `show ip interface brief`, `show ip route`,
`show ip dhcp pool` et `show ip nat statistics`. Les sorties exactes peuvent
varier selon la version IOS et le client; les adresses et résultats décrits
doivent rester identiques.

## Livrable — À rendre

Remettez le schéma annoté, les configurations IOS et BIND, les paramètres
reçus par un client, les sorties des vérifications et une explication courte
de l’ordre DHCP → DNS → routage/NAT lors de l’accès au site.

## Dépannage et remise à zéro

Comparez les adresses et passerelles VPCS au plan d'adressage, puis vérifiez les états avec les commandes `show` indiquées dans la correction. N'appliquez aucune modification à un équipement hors du projet GNS3. Pour effacer la configuration de l'exercice, restaurez le snapshot ou redémarrez les nœuds sans sauvegarder leurs changements.
