**Niveau de difficulté : Avancé**

# IPsec : comparer et choisir des paramètres actuels

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Deux routeurs IOSv (`R1` et `R2`) relient des sous-réseaux de documentation dans un projet GNS3 isolé ; la mission porte sur « ipsec : comparer et choisir des paramètres actuels puis d'observer l'état du tunnel ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Lire une proposition IKE/IPsec et repérer les paramètres acceptables ou obsolètes; configurer un profil de labo moderne et documenter la compatibilité.

## Prérequis

Connaître chiffrement, intégrité, IKE, ESP. Deux routeurs IOSv/CSR dans un WAN isolé; ne pas utiliser de pair tiers ni d’algorithmes faibles en trafic réel.

## Topologie isolée

R1 WAN `203.0.113.1`, R2 WAN `.2`, réseaux LAN de documentation. Aucun accès à Internet; PSK fictive gardée localement.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
! Variante IKEv1 d’illustration si l’image l’impose; préférer IKEv2 sur plateforme compatible
configure terminal
crypto isakmp policy 10
 encr aes 256
 hash sha256
 authentication pre-share
 group 14
 lifetime 3600
! ESP avec confidentialité et intégrité
crypto ipsec transform-set LAB-ESP esp-aes 256 esp-sha256-hmac
 mode tunnel
 end
 ! Rejeter en revue toute proposition utilisant DES/3DES, MD5 ou DH faible;
! ne pas activer ces algorithmes pour « tester » une faiblesse.
```

## Validation

```text
show crypto isakmp policy
show crypto ipsec transform-set
show crypto isakmp sa
show crypto ipsec sa
```

### Résultats attendus

La politique indique AES-256, SHA-256, authentification PSK de labo et DH14 (minimum de compatibilité historique; utiliser les groupes plus robustes recommandés par l’équipement et la politique actuelle). La transform-set utilise ESP AES et HMAC-SHA-256. L’image peut ne pas prendre en charge chaque suite; ne pas abaisser la sécurité, signaler plutôt l’incompatibilité.

## Livrable

Joindre tableau algorithme/fonction/état (retenu ou rejeté), version IOS, sortie show et explication du choix. Aucune tentative de déchiffrement ou d’attaque n’est demandée; effacer les paramètres après l’exercice.

## Dépannage et remise à zéro

Vérifiez d'abord le routage et les pings du réseau de transit, puis `show crypto ikev2 sa`, `show crypto isakmp sa` et `show crypto ipsec sa` selon le protocole employé. Une SA absente peut signaler une image sans fonction crypto, une proposition incompatible, une identité/PSK différente ou l'absence de trafic intéressant. Confirmez les commandes avec `crypto ?`; ne retirez pas le chiffrement pour faire passer le test. Restaurer le snapshot remet les deux pairs à l'état initial.
