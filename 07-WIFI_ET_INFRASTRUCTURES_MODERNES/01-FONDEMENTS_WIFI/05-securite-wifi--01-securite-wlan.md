**Niveau de difficulté : Avancé**

# Lab 05 — Sécurité WLAN

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Séparer utilisateurs et gestion dans une maquette, tout en distinguant contrôle IP d’une authentification radio WPA2/WPA3.

## Fiche du lab

- **Durée :** 60 à 90 minutes
- **Scénario :** un petit bureau de maquette propose un WLAN interne aux employés et un WLAN invité. Les invités ont accès au réseau externe de test, mais ne doivent pas joindre les clients ou serveurs internes.
- **Objectifs :** choisir une sécurité WLAN moderne, séparer les usages par SSID/VLAN, restreindre le trafic invité, vérifier l’association et prouver les accès permis/refusés.
- **Matériel et prérequis :** point d’accès/contrôleur ou simulateur compatible avec les modes choisis, deux clients et un routeur/pare-feu isolé ; notions de SSID, VLAN, DHCP et ACL. Les menus et commandes dépendent fortement du modèle : appliquer la politique via l’interface/documentation de la plateforme du lab.

> Créer une clé temporaire unique pour la maquette au moment du TP. Ne pas mettre de secret dans le rapport ou dans cette fiche. Ne jamais relier ce WLAN de test à un réseau tiers ou de production.

## Matériel et plan de réseau

Matériel : AP ou contrôleur gérant deux SSID et VLAN, commutateur trunk, routeur IOS avec sous-interfaces 802.1Q, deux clients Wi-Fi et un serveur HTTPS de test sur un segment de transit isolé. Si la plateforme ne gère pas WPA3, utiliser WPA2-AES pour l’exercice et noter cette limite ; ne pas prétendre avoir testé un mode non pris en charge.

| SSID | Usage | VLAN / réseau d’exemple | Politique |
|---|---|---|---|
| `BUREAU-LAB` | Employés | VLAN 20, `10.20.0.0/24` | HTTPS vers serveur interne de test uniquement |
| — | Serveur interne | VLAN 21, `10.21.0.0/24` | HTTPS de test |
| `INVITES-LAB` | Visiteurs | VLAN 30, `10.30.0.0/24` | HTTPS vers serveur de test uniquement ; réseaux internes bloqués |

L’AP/contrôleur transporte chaque SSID vers son VLAN. Les passerelles sont `10.20.0.1`, `10.21.0.1` et `10.30.0.1`; le serveur interne HTTPS est `10.21.0.10` et le serveur externe HTTPS de test `198.51.100.20`. Les adresses sont réservées à la documentation et restent dans la maquette.

## Étapes détaillées

1. Relever dans l’interface de l’AP/contrôleur les modes supportés par l’AP et les clients. Créer les deux SSID, les associer respectivement aux VLAN 20 et 30, choisir WPA3 si compatible partout ou WPA2-AES si nécessaire, et saisir des identifiants temporaires distincts. Désactiver WEP, TKIP et WPS pour ce TP.
2. Créer les VLAN et le trunk de l’AP sur le commutateur. Configurer les passerelles/sous-interfaces et la politique IOS ci-dessous. Le VLAN 30 ne reçoit aucune route vers une destination autre que ses services nécessaires et le serveur HTTPS de test.
3. Créer un pool DHCP par VLAN ou vérifier leur présence. Connecter un client à chaque SSID ; relever le VLAN/IP/passerelle. Tester également une association avec une clé erronée.
4. Depuis un client employé, lancer `curl -k --connect-timeout 3 https://10.21.0.10/`. Depuis l’invité, lancer la même commande vers `https://198.51.100.20/`. Démarrer les services HTTPS de test avant ces essais (par exemple `openssl s_server -accept 443 -cert serveur.crt -key serveur.key -www` sur les serveurs dédiés).
5. Depuis l’invité, tenter l’accès HTTPS à `10.21.0.10`, à l’administration de l’AP et à un autre client invité : ces essais doivent échouer. L’isolation des clients associés au même AP doit être activée sur l’AP ; une ACL de passerelle ne filtre pas les trames échangées directement dans un même VLAN.
6. Vérifier `show access-lists`, les baux DHCP et les journaux côté AP/contrôleur.
7. Supprimer la configuration du lab, les comptes et les clés temporaires, puis confirmer que les SSID temporaires ont disparu.

## Correction complète — politique de référence

La configuration radio dépend de l’AP/contrôleur : saisir les paramètres suivants dans l’interface de la plateforme et vérifier l’état effectivement négocié. Cette partie est une manipulation de l’AP, pas un exercice de mémorisation :

| Paramètre | `BUREAU-LAB` | `INVITES-LAB` |
|---|---|---|
| Authentification | WPA3-Enterprise + RADIUS/certificat, ou WPA2-Enterprise/AES si contrainte | WPA3-Personal/SAE avec clé temporaire propre au lab, ou méthode invitée dédiée disponible |
| Chiffrement | AES/CCMP ou suite moderne négociée | AES/CCMP |
| Affectation | VLAN 20 | VLAN 30 |
| Administration AP | Non accessible aux clients | Explicitement bloquée |
| Isolation client | Selon besoin métier | Activée si disponible |

Exemple de ports d’un commutateur Cisco IOS (adapter les ports) :

```text
configure terminal
vlan 20
 name WLAN-EMPLOYES
vlan 21
 name SERVEURS-LAB
vlan 30
 name WLAN-INVITES
!
interface GigabitEthernet0/1
 description TRUNK_VERS_ROUTEUR
 switchport mode trunk
 switchport trunk allowed vlan 20,21,30
!
interface GigabitEthernet0/2
 description TRUNK_VERS_AP
 switchport mode trunk
 switchport trunk allowed vlan 20,30
!
interface GigabitEthernet0/3
 description SERVEUR_INTERNE
 switchport mode access
 switchport access vlan 21
 spanning-tree portfast
end
```

Le routeur doit avoir une interface trunk vers le commutateur et une interface de transit vers `198.51.100.0/24`. Adapter les noms d’interfaces ; ne réutiliser aucun sous-réseau déjà présent.

```text
configure terminal
interface GigabitEthernet0/0
 no shutdown
!
ip dhcp excluded-address 10.20.0.1 10.20.0.20
ip dhcp excluded-address 10.30.0.1 10.30.0.20
ip dhcp pool EMPLOYES-LAB
 network 10.20.0.0 255.255.255.0
 default-router 10.20.0.1
ip dhcp pool INVITES-LAB
 network 10.30.0.0 255.255.255.0
 default-router 10.30.0.1
!
interface GigabitEthernet0/0.20
 encapsulation dot1Q 20
 ip address 10.20.0.1 255.255.255.0
 ip access-group EMPLOYES-IN in
!
interface GigabitEthernet0/0.21
 encapsulation dot1Q 21
 ip address 10.21.0.1 255.255.255.0
!
interface GigabitEthernet0/0.30
 encapsulation dot1Q 30
 ip address 10.30.0.1 255.255.255.0
 ip access-group INVITES-IN in
!
interface GigabitEthernet0/1
 description TRANSIT_SERVEUR_EXTERNE_LAB
 ip address 198.51.100.1 255.255.255.0
 no shutdown
!
ip access-list extended EMPLOYES-IN
 permit udp any eq bootpc any eq bootps
 permit tcp 10.20.0.0 0.0.0.255 host 10.21.0.10 eq 443
 deny ip any any log
!
ip access-list extended INVITES-IN
 permit udp any eq bootpc any eq bootps
 permit tcp 10.30.0.0 0.0.0.255 host 198.51.100.20 eq 443
 deny ip 10.30.0.0 0.0.0.255 10.0.0.0 0.255.255.255
 deny ip 10.30.0.0 0.0.0.255 172.16.0.0 0.15.255.255
 deny ip 10.30.0.0 0.0.0.255 192.168.0.0 0.0.255.255
 deny ip any any log
end
```

L’ACL employé autorise le DHCP et l’unique service interne HTTPS. L’ACL invité autorise DHCP et l’unique serveur externe de test, puis bloque tout autre trafic, y compris les réseaux privés. Aucun DNS n’est configuré dans ce test ; ajouter une règle limitée à un résolveur réel si nécessaire. Les interfaces internes et le trunk de transit sont à adapter. Ces ACL sont sans état et appliquées en entrée aux VLAN ; vérifier le chemin retour dans la topologie réelle.

## Tests et analyse positive / négative

| Test | Résultat attendu |
|---|---|
| Client employé s’authentifie avec ses identifiants de test | Association réussie, VLAN 20 et paramètres IP attendus |
| Client invité utilise la clé de lab correcte | Association réussie, VLAN 30 et paramètres IP attendus |
| Client invité utilise un secret incorrect | Association refusée ; aucun accès IP obtenu |
| Client employé atteint `10.21.0.10:443` | Réussi si le service HTTPS est démarré |
| Client invité atteint `198.51.100.20:443` | Réussi si le service HTTPS est démarré |
| Client employé tente une autre destination IP | Refusé par `EMPLOYES-IN` |
| Client invité atteint un réseau privé, le VLAN 20 ou l’interface de gestion AP | Refusé, compteur/log de blocage visible |
| Client invité atteint un autre client invité | Refusé si l’isolation client est activée ; sinon le noter comme limite et bloquer par politique |

Vérifier sur le contrôleur/AP l’algorithme réellement négocié, l’association et le VLAN ; sur le routeur, utiliser `show access-lists`, `show ip interface GigabitEthernet0/0.20`, `show ip interface GigabitEthernet0/0.30` et `show ip route`. Une association radio réussie seule ne démontre pas l’isolement L3/L4.

**Retour arrière :** retirer les ACL avec `no ip access-group EMPLOYES-IN in` et `no ip access-group INVITES-IN in` sur leurs sous-interfaces, puis supprimer les listes nommées et pools DHCP. Supprimer les sous-interfaces/VLAN/SSID de lab seulement s’ils n’existaient pas avant l’exercice ; sinon restaurer la configuration initiale.

## Atelier pratique GNS3 — Sécuriser le chemin client et management

**Limite de simulation Wi-Fi :** GNS3 avec IOSv/IOSvL2 ne fournit pas de nœud radio/AP/WLC générique et ne simule ni RF, ni RSSI, ni association. Cet atelier utilise uniquement des VPCS câblés pour valider le transport Ethernet/IP; les comportements radio mentionnés se vérifient dans Packet Tracer compatible ou sur du matériel autorisé.

**Mise en place :** Dans un projet isolé, ajouter R1 (IOSv), SW1 (IOSvL2) et PC1/PC2 (VPCS); relier SW1 Gi0/0–PC1, Gi0/1–PC2, Gi0/2–R1 Gi0/0. Adapter les noms aux interfaces disponibles de l’image. Dans la console IOS de SW1, créer VLAN10 et affecter les trois ports en accès; sur R1, adresser Gi0/0. Dans les consoles VPCS, configurer les adresses ci-dessous.

```text
SW1# configure terminal
SW1(config)# vlan 10
SW1(config-vlan)# name LAB
SW1(config-vlan)# exit
SW1(config)# interface range gi0/0 - 2
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 10
SW1(config-if-range)# no shutdown
SW1(config)# end
R1# configure terminal
R1(config)# interface g0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
R1(config-if)# end
PC1> ip 192.0.2.10/24 192.0.2.1
PC2> ip 192.0.2.20/24 192.0.2.1
```

**Manipulation :**

Sur la maquette uniquement, mettre PC1 en VLAN10 (gestion) et PC2 en VLAN20 (client), puis appliquer une ACL entrante sur la sous-interface cliente. Cela vérifie la segmentation IP, pas WPA.

```text
SW1(config)# vlan 20
SW1(config)# interface gi0/1
SW1(config-if)# switchport access vlan 20
SW1(config)# interface gi0/2
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,20
R1(config)# interface g0/0
R1(config-if)# no ip address
R1(config)# interface g0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 192.0.2.1 255.255.255.0
R1(config)# interface g0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 198.51.100.1 255.255.255.0
R1(config)# ip access-list extended CLIENT-BLOCK-MGMT
R1(config-ext-nacl)# deny ip 198.51.100.0 0.0.0.255 192.0.2.0 0.0.0.255
R1(config-ext-nacl)# permit ip any any
R1(config)# interface g0/0.20
R1(config-subif)# ip access-group CLIENT-BLOCK-MGMT in
PC1> ip 192.0.2.10/24 192.0.2.1
PC2> ip 198.51.100.20/24 198.51.100.1
```
La validation d’association/WPA reste sur Packet Tracer compatible ou AP réel autorisé.

**Vérification et résultat attendu :**

```text
SW1# show vlan brief
SW1# show interfaces trunk
R1# show access-lists
PC1> ping 192.0.2.1
PC2> ping 198.51.100.1
PC2> ping 192.0.2.10
```

PC2 atteint sa passerelle VLAN20 mais ne joint pas PC1 en VLAN10; l’ACL bloque le réseau de gestion. Aucun résultat ne prouve WPA2/WPA3.

**Dépannage et remise à zéro :** Vérifier sens ACL et sous-réseaux; retirer ACL et VLAN de test ou fermer le projet sans sauvegarder. Ne pas employer de clé réelle.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
