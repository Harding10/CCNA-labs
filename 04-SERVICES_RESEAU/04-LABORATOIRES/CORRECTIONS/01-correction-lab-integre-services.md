**Niveau de difficulté : Avancé**

# Correction — Déployer DHCP, DNS et PAT dans une maquette

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans la topologie GNS3 isolée du lab, les routeurs IOS et VPCS représentent un petit réseau de services `192.0.2.0/24` ; la mission porte sur « correction — déployer dhcp, dns et pat dans une maquette puis de vérifier le résultat de bout en bout ».

Cette correction correspond à
[l’énoncé du lab intégré](../ENONCES/01-lab-integre-services.md). Elle donne
les configurations manquantes de R2 et des hôtes et les résultats attendus.
Le lab doit rester isolé; les réseaux sont des préfixes de documentation.

## Objectifs

- Valider ensemble l’attribution DHCP, la résolution DNS et la traduction PAT.
- Comparer les résultats observés aux paramètres et adresses attendus.
- Savoir isoler un défaut de service par couche.

## Prérequis et sécurité

Packet Tracer ou GNS3, deux routeurs IOS, deux clients et un serveur Linux
BIND/HTTP (ou un serveur Packet Tracer). Gardez tous les équipements dans un
réseau virtuel isolé et n’utilisez pas les adresses de documentation hors du
lab.

Dans GNS3, les deux clients qui testent DNS et HTTP doivent être des hôtes
Linux; VPCS peut vérifier le bail DHCP et la connectivité IP, mais ne fournit
pas de navigateur Web. Dans Packet Tracer, utilisez les PC et Services intégrés.

## Topologie corrigée et adressage

```text
PC-A / PC-B — SW1 — R1 G0/0 192.0.2.1/24
                          R1 G0/1 198.51.100.1/24 — R2 G0/0 198.51.100.2/24
                                                           R2 G0/1 203.0.113.1/24
                                                           DNS/HTTP 203.0.113.53/24
```

Les clients obtiennent `.100` et `.101` (l’ordre des baux peut varier). Le
serveur est DNS et HTTP sur la même machine, avec passerelle `203.0.113.1`.

## Configuration IOS

Sur R1, la configuration de l’énoncé s’applique sans modification :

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

Configurez R2 :

```text
enable
configure terminal
interface GigabitEthernet0/0
 description VERS-R1
 ip address 198.51.100.2 255.255.255.0
 no shutdown
exit
interface GigabitEthernet0/1
 description RESEAU-SERVEUR
 ip address 203.0.113.1 255.255.255.0
 no shutdown
end
```

Sur le serveur, configurez l’adresse `203.0.113.53/24` et la route par défaut
`203.0.113.1`. La zone BIND du sujet publie `ns1.lab.test` et
`www.lab.test` vers cette même adresse. Après avoir validé la zone, activez
HTTP dans Packet Tracer ou lancez un service HTTP de test local dans GNS3 :

```sh
mkdir -p "$HOME/lab-web"
printf 'Services CCNA lab OK\n' > "$HOME/lab-web/index.html"
cd "$HOME/lab-web"
python3 -m http.server 8080 --bind 203.0.113.53
```

## Vérification et résultats attendus

1. Depuis R1, confirmez `show ip interface brief`, `show ip route` et
   `ping 198.51.100.2`.
2. Depuis R2, testez `ping 203.0.113.53`; vérifiez l’écoute DNS/HTTP sur le
   serveur avant d’impliquer les clients.
3. Sur R1, confirmez les baux avec `show ip dhcp binding`. Les clients doivent
   avoir le masque `/24`, la passerelle `192.0.2.1`, le DNS `203.0.113.53` et
   le suffixe `lab.test`.
4. Depuis chaque client, exécutez `ping 192.0.2.1` puis
   `nslookup www.lab.test 203.0.113.53` (ou `dig @203.0.113.53 www.lab.test A`).
5. Ouvrez `http://www.lab.test:8080/` (port 80 dans Packet Tracer). Sur R1, observez
   `show ip nat translations`, `show ip nat statistics` et
   `show access-lists CLIENTS-LAB`.

## Résultats attendus et diagnostic

La réponse DNS est `203.0.113.53`; les requêtes HTTP traversent le routeur et
produisent des traductions dont l’adresse inside-global est
`198.51.100.1`. Si DHCP fonctionne mais DNS échoue, vérifiez l’option DHCP,
l’accès IP à `.53`, BIND et le record A. Si DNS fonctionne mais HTTP échoue,
contrôlez le service HTTP et l’état NAT. Dans Packet Tracer, les menus
Serveur > Services remplacent la configuration BIND/Linux.

## Livrable de correction

Joignez les configurations IOS/BIND, un bail client, une réponse DNS et une
entrée PAT. N’interprétez pas une table NAT vide avant le premier flux comme
une erreur.
