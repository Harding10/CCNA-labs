**Niveau de difficulté : Avancé**

# VPN IPsec : formaliser une politique et vérifier un tunnel isolé

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Deux routeurs IOSv (`R1` et `R2`) relient des sous-réseaux de documentation dans un projet GNS3 isolé ; la mission porte sur « vpn ipsec : formaliser une politique et vérifier un tunnel isolé puis d'observer l'état du tunnel ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Associer confidentialité, intégrité, authentification des pairs et sélecteurs de trafic à une politique IPsec de site à site simulée.

## Prérequis

IPv4/routage, notion IKE/IPsec et deux routeurs IOS supportant crypto. GNS3/EVE-NG avec images autorisées; algorithmes et commandes dépendent des versions.

## Topologie isolée

R1 LAN `192.0.2.0/24`, WAN simulé `203.0.113.1`; R2 WAN `203.0.113.2`, LAN `198.51.100.0/24`; postes `.10` des deux LAN. WAN GNS3 privé sans interface Internet. Préconfigurer les adresses de ces interfaces et vérifier la joignabilité WAN entre pairs avant IPsec.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
! Exemple IOS classique à adapter uniquement dans les routeurs jetables
! R1: paramètres de démonstration; secret partagé fictif
configure terminal
crypto isakmp policy 10
 encr aes 256
 hash sha256
 authentication pre-share
 group 14
crypto isakmp key LAB-PSK-Replace address 203.0.113.2
crypto ipsec transform-set LAB-ESP esp-aes 256 esp-sha256-hmac
 mode tunnel
ip access-list extended VPN-SELECTORS
 permit ip 192.0.2.0 0.0.0.255 198.51.100.0 0.0.0.255
crypto map LAB-MAP 10 ipsec-isakmp
 set peer 203.0.113.2
 set transform-set LAB-ESP
 match address VPN-SELECTORS
interface GigabitEthernet0/1
 crypto map LAB-MAP
end
! R2: politique symétrique, peer et sélecteur inversés
configure terminal
crypto isakmp policy 10
 encr aes 256
 hash sha256
 authentication pre-share
 group 14
crypto isakmp key LAB-PSK-Replace address 203.0.113.1
crypto ipsec transform-set LAB-ESP esp-aes 256 esp-sha256-hmac
 mode tunnel
ip access-list extended VPN-SELECTORS
 permit ip 198.51.100.0 0.0.0.255 192.0.2.0 0.0.0.255
crypto map LAB-MAP 10 ipsec-isakmp
 set peer 203.0.113.1
 set transform-set LAB-ESP
 match address VPN-SELECTORS
interface GigabitEthernet0/1
 crypto map LAB-MAP
end
```

## Validation

```text
show crypto isakmp sa
show crypto ipsec sa
show crypto map
show access-lists VPN-SELECTORS
! Générer seulement un ping entre les deux hôtes de labo pour amorcer le tunnel.
```

### Résultats attendus

Le trafic LAN↔LAN déclenche l’association; les compteurs encaps/decaps IPsec augmentent et un flux non inclus dans les sélecteurs ne déclenche pas le tunnel. Si IKE n’est pas supporté par l’image, consigner la limitation et valider la matrice de politique/configuration sans simuler un pair externe. La clé partagée ci-dessus est illustrative uniquement.

## Livrable

Livrer diagramme, tableau pairs/algorithmes/sélecteurs, sorties show expurgées, test LAN↔LAN et décision de compatibilité. Effacer toute clé fictive et démonter l’émulation.

## Dépannage et remise à zéro

Vérifiez d'abord le routage et les pings du réseau de transit, puis `show crypto ikev2 sa`, `show crypto isakmp sa` et `show crypto ipsec sa` selon le protocole employé. Une SA absente peut signaler une image sans fonction crypto, une proposition incompatible, une identité/PSK différente ou l'absence de trafic intéressant. Confirmez les commandes avec `crypto ?`; ne retirez pas le chiffrement pour faire passer le test. Restaurer le snapshot remet les deux pairs à l'état initial.
