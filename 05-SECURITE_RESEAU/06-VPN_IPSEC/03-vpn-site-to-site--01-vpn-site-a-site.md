**Niveau de difficulté : Avancé**

# Lab 04 — Tunnel VPN IPsec site-à-site

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>

## Scénario

Deux routeurs IOSv (`R1` et `R2`) relient des sous-réseaux de documentation dans un projet GNS3 isolé ; la mission porte sur « tunnel vpn ipsec site-à-site puis d'observer l'état du tunnel ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

## Fiche du lab

- **Durée :** 90 à 120 minutes
- **Scénario :** deux sites de maquette échangent le trafic entre leurs LAN au travers d’un réseau de transit non fiable. Le tunnel ne doit transporter que le trafic des deux LAN de lab.
- **Objectifs :** construire un tunnel routé IPsec IKEv2, vérifier le chiffrement avec des compteurs et valider les accès autorisés/refusés.
- **Matériel :** GNS3 avec deux routeurs virtuels IOS/IOS XE qui prennent en charge IKEv2, IPsec et les interfaces VTI (par exemple une image IOSv/CSR1000v compatible et correctement licenciée), deux VPCS ou hôtes Linux ; liens isolés. Les commandes ci-dessous sont un exemple IOS XE représentatif, pas une configuration universelle.

> **Isolation :** ne reliez pas le réseau de transit de cette maquette à Internet ou à un réseau d’entreprise. Les clés entre chevrons sont des marqueurs : remplacez-les par une PSK temporaire unique au lab avant de saisir les commandes. Ne pas enregistrer ni partager cette PSK.

## Topologie et adressage

```text
PC-A 10.10.10.10/24                       10.20.20.10/24 PC-B
GW 10.10.10.1                                      GW 10.20.20.1
      | G0/0                                          G0/0 |
     R1 G0/1 -------- transit 203.0.113.0/30 -------- G0/1 R2
            .1                                     .2
       Tunnel0 10.255.0.1/30                 Tunnel0 10.255.0.2/30
```

Le réseau `203.0.113.0/30` est réservé à la documentation. Dans GNS3, connecter G0/1 de R1 et R2 au même segment Ethernet de transit, puis configurer PC-A et PC-B sur les interfaces LAN indiquées. Aucune route par défaut n’est requise pour ce test.

## Étapes

1. Vérifier les modèles, versions IOS/IOS XE et licences. Confirmer la prise en charge de `crypto ikev2`, `crypto ipsec profile` et `tunnel protection ipsec profile` avec l’aide `?`. Si une commande ou fonction manque, utiliser une image compatible plutôt que supprimer la protection.
2. Construire le câblage et configurer les adresses physiques et LAN. Depuis chaque routeur, vérifier le ping vers l’adresse de transit du pair. Ajouter les routes statiques vers le LAN distant via l’interface Tunnel0 (après création du tunnel).
3. Créer sur chaque routeur une proposition IKEv2, une politique, un keyring avec identité du pair, un profil IKEv2 et un profil IPsec. Utiliser des paramètres identiques et une PSK de lab identique sur les deux pairs.
4. Créer le tunnel VTI avec l’adresse tunnel locale et le pair opposé, puis activer le profil IPsec sur Tunnel0. Ajouter la route du LAN distant par Tunnel0.
5. Vérifier que les LAN ne se joignent pas encore ou que les associations ne sont pas établies avant trafic. Depuis PC-A, générer un ping vers PC-B, puis répéter. Vérifier les associations IKEv2/IPsec et l’augmentation des compteurs dans les deux sens.
6. Tester un service autorisé sur PC-B (par exemple `python3 -m http.server 8080 --bind 10.20.20.10`, dans un terminal du PC-B). Tester également un hôte d’un réseau non déclaré : il ne doit pas être routé par ce tunnel. Pour ce test, ne connecter que des hôtes de lab.
7. Interrompre le tunnel ou utiliser une PSK incorrecte sur une copie de la configuration pour observer l’échec de négociation. Rétablir ensuite la PSK correcte et vérifier la reprise. Ne pas modifier le réseau d’un tiers.
8. Relever les versions, états et compteurs sans afficher les secrets. Retirer le tunnel et restaurer l’état initial avec la procédure ci-dessous.

## Correction complète — R1

Remplacer `<PSK_TEMPORAIRE_UNIQUE>` par la même valeur secrète de lab sur R1 et R2. La commande `key` est sensible à la syntaxe de l’image ; l’aide IOS peut demander une variante différente.

```text
enable
configure terminal
hostname R1
!
interface GigabitEthernet0/0
 description LAN_SITE_A
 ip address 10.10.10.1 255.255.255.0
 no shutdown
!
interface GigabitEthernet0/1
 description TRANSIT_NON_FIABLE_LAB
 ip address 203.0.113.1 255.255.255.252
 no shutdown
!
crypto ikev2 proposal LAB-IKEV2-PROP
 encryption aes-cbc-256
 integrity sha256
 group 14
crypto ikev2 policy 10
 proposal LAB-IKEV2-PROP
crypto ikev2 keyring LAB-KEYRING
 peer R2
  address 203.0.113.2
  pre-shared-key local <PSK_TEMPORAIRE_UNIQUE>
  pre-shared-key remote <PSK_TEMPORAIRE_UNIQUE>
crypto ikev2 profile LAB-IKEV2-PROFILE
 match identity remote address 203.0.113.2 255.255.255.255
 authentication remote pre-share
 authentication local pre-share
 keyring local LAB-KEYRING
crypto ipsec transform-set LAB-ESP esp-aes 256 esp-sha256-hmac
 mode tunnel
crypto ipsec profile LAB-IPSEC-PROFILE
 set transform-set LAB-ESP
 set ikev2-profile LAB-IKEV2-PROFILE
!
interface Tunnel0
 description VTI_IPSEC_SITE_A_VERS_B
 ip address 10.255.0.1 255.255.255.252
 tunnel source GigabitEthernet0/1
 tunnel destination 203.0.113.2
 tunnel mode ipsec ipv4
 tunnel protection ipsec profile LAB-IPSEC-PROFILE
 no shutdown
!
ip route 10.20.20.0 255.255.255.0 Tunnel0
end
```

## Correction complète — R2

```text
enable
configure terminal
hostname R2
!
interface GigabitEthernet0/0
 description LAN_SITE_B
 ip address 10.20.20.1 255.255.255.0
 no shutdown
!
interface GigabitEthernet0/1
 description TRANSIT_NON_FIABLE_LAB
 ip address 203.0.113.2 255.255.255.252
 no shutdown
!
crypto ikev2 proposal LAB-IKEV2-PROP
 encryption aes-cbc-256
 integrity sha256
 group 14
crypto ikev2 policy 10
 proposal LAB-IKEV2-PROP
crypto ikev2 keyring LAB-KEYRING
 peer R1
  address 203.0.113.1
  pre-shared-key local <PSK_TEMPORAIRE_UNIQUE>
  pre-shared-key remote <PSK_TEMPORAIRE_UNIQUE>
crypto ikev2 profile LAB-IKEV2-PROFILE
 match identity remote address 203.0.113.1 255.255.255.255
 authentication remote pre-share
 authentication local pre-share
 keyring local LAB-KEYRING
crypto ipsec transform-set LAB-ESP esp-aes 256 esp-sha256-hmac
 mode tunnel
crypto ipsec profile LAB-IPSEC-PROFILE
 set transform-set LAB-ESP
 set ikev2-profile LAB-IKEV2-PROFILE
!
interface Tunnel0
 description VTI_IPSEC_SITE_B_VERS_A
 ip address 10.255.0.2 255.255.255.252
 tunnel source GigabitEthernet0/1
 tunnel destination 203.0.113.1
 tunnel mode ipsec ipv4
 tunnel protection ipsec profile LAB-IPSEC-PROFILE
 no shutdown
!
ip route 10.10.10.0 255.255.255.0 Tunnel0
end
```

Le jeu d’algorithmes est volontairement explicite et doit être adapté aux recommandations de sécurité et aux capacités des deux images. La PSK commune est ici un compromis de maquette, pas une recommandation pour un déploiement. Aucune règle NAT n’est nécessaire dans cette topologie ; si une maquette ajoute du NAT, il faut exempter le trafic inter-LAN de la traduction avant le NAT général.

## Vérifications et tests positifs / négatifs

Sur les deux routeurs :

```text
show ip interface brief
show ip route
show interface Tunnel0
show crypto ikev2 sa
show crypto ipsec sa
```

| Test | Résultat attendu |
|---|---|
| Ping PC-A vers sa passerelle, et PC-B vers sa passerelle | Réussi avant et après tunnel |
| Ping PC-A vers PC-B après génération du trafic | Réussi ; compteurs encapsulation/désencapsulation augmentent |
| Connexion PC-A au service TCP/8080 de PC-B | Réussie à travers le tunnel |
| Connexion à un réseau non configuré comme LAN distant | Échec / aucune route par ce tunnel |
| PSK incorrecte ou pair distant arrêté | IKE/IPsec ne s’établit pas ; le LAN distant est inaccessible |
| PSK restaurée et trafic relancé | Négociation et service reprennent |

Une SA active sans trafic ne suffit pas à démontrer que les paquets utiles traversent le tunnel : vérifier les compteurs avant/après un flux. Si le ping échoue, contrôler d’abord l’adressage des hôtes et leurs pare-feu, puis les routes LAN, l’état de Tunnel0, IKEv2 et les compteurs IPsec.

## Compatibilité et remise à zéro

- **Packet Tracer :** les versions et modèles ne prennent pas tous en charge IKEv2/VTI ; certaines ne fournissent qu’un sous-ensemble IPsec/crypto map ou des fonctions simplifiées. Ne pas considérer une simulation réussie dans Packet Tracer comme équivalente à cette configuration VTI.
- **GNS3 :** cette correction cible une image IOS/IOS XE supportant les commandes citées. La disponibilité dépend de l’image, de sa version, de la licence et des ressources hôte. Valider chaque commande avec `?` avant le lab. Une image ne supportant pas IPsec ne peut pas réaliser la partie chiffrement.
- **Retour arrière :** depuis la console, sur chaque routeur, retirer d’abord la route distante (`no ip route ... Tunnel0`), puis `no interface Tunnel0`. Ensuite retirer les objets de crypto créés (`no crypto ipsec profile LAB-IPSEC-PROFILE`, `no crypto ipsec transform-set LAB-ESP`, `no crypto ikev2 profile LAB-IKEV2-PROFILE`, `no crypto ikev2 keyring LAB-KEYRING`, `no crypto ikev2 policy 10`, `no crypto ikev2 proposal LAB-IKEV2-PROP`) et restaurer les adresses/interfaces de l’état initial. Vérifier qu’aucune configuration VPN de lab ne subsiste et supprimer la PSK des notes locales.
