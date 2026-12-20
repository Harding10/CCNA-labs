**Niveau de difficulté : Avancé**

# IPsec : comparer mode transport et mode tunnel

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Deux routeurs IOSv (`R1` et `R2`) relient des sous-réseaux de documentation dans un projet GNS3 isolé ; la mission porte sur « ipsec : comparer mode transport et mode tunnel puis d'observer l'état du tunnel ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Comparer l’enveloppe protégée en mode transport et en mode tunnel et choisir le mode adapté à deux cas d’usage de laboratoire.

## Prérequis

Connaître IP/ESP et une transform-set IOS; deux routeurs d’émulation compatibles. La capture est limitée au lien WAN GNS3 de ce lab.

## Topologie isolée

R1 `203.0.113.1`, R2 `203.0.113.2`, hôtes LAN en `192.0.2.0/24` et `198.51.100.0/24`. Aucun lien externe; configurer les adresses d’interface et la joignabilité WAN entre pairs avant l’exercice, puis générer uniquement un ping de test.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
! R1: créer les profils, sélecteur, pair et crypto map
configure terminal
crypto isakmp policy 10
 encr aes 256
 hash sha256
 authentication pre-share
 group 14
crypto isakmp key LAB-PSK-Replace address 203.0.113.2
crypto ipsec transform-set LAB-TRANSPORT esp-aes 256 esp-sha256-hmac
 mode transport
crypto ipsec transform-set LAB-TUNNEL esp-aes 256 esp-sha256-hmac
 mode tunnel
ip access-list extended LAB-SELECTOR
 permit ip 192.0.2.0 0.0.0.255 198.51.100.0 0.0.0.255
crypto map LAB-MAP 10 ipsec-isakmp
 set peer 203.0.113.2
 set transform-set LAB-TRANSPORT
 match address LAB-SELECTOR
interface GigabitEthernet0/1
 crypto map LAB-MAP
end
! R2: mêmes profils, sélecteur inversé et pair R1
configure terminal
crypto isakmp policy 10
 encr aes 256
 hash sha256
 authentication pre-share
 group 14
crypto isakmp key LAB-PSK-Replace address 203.0.113.1
crypto ipsec transform-set LAB-TRANSPORT esp-aes 256 esp-sha256-hmac
 mode transport
crypto ipsec transform-set LAB-TUNNEL esp-aes 256 esp-sha256-hmac
 mode tunnel
ip access-list extended LAB-SELECTOR
 permit ip 198.51.100.0 0.0.0.255 192.0.2.0 0.0.0.255
crypto map LAB-MAP 10 ipsec-isakmp
 set peer 203.0.113.1
 set transform-set LAB-TRANSPORT
 match address LAB-SELECTOR
interface GigabitEthernet0/1
 crypto map LAB-MAP
end
! Pour la seconde passe, remplacer set transform-set LAB-TRANSPORT par
! set transform-set LAB-TUNNEL dans chaque crypto map et refaire le test.
```

## Validation

```text
show crypto ipsec transform-set
show crypto map
show crypto ipsec sa
! Capturer uniquement les paquets du lien WAN GNS3 pendant les deux pings de labo.
```

### Résultats attendus

En transport, la charge utile IP est protégée et l’en-tête IP d’origine reste visible; en tunnel, le paquet IP original est encapsulé dans un nouveau paquet. Le tunnel site-à-site est normalement le choix du cas inter-réseaux; transport peut convenir à une protection hôte-à-hôte. Les champs visibles exacts dépendent d’ESP/plateforme; le contenu chiffré reste illisible.

## Livrable

Livrer schéma avant/après, sorties show, capture anonymisée du seul réseau d’émulation et tableau des cas d’usage. Supprimer la crypto map de test et aucune capture externe.

## Dépannage et remise à zéro

Vérifiez d'abord le routage et les pings du réseau de transit, puis `show crypto ikev2 sa`, `show crypto isakmp sa` et `show crypto ipsec sa` selon le protocole employé. Une SA absente peut signaler une image sans fonction crypto, une proposition incompatible, une identité/PSK différente ou l'absence de trafic intéressant. Confirmez les commandes avec `crypto ?`; ne retirez pas le chiffrement pour faire passer le test. Restaurer le snapshot remet les deux pairs à l'état initial.
