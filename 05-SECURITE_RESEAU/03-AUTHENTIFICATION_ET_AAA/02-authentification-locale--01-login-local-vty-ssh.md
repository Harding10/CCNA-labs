**Niveau de difficulté : Intermédiaire**

# Authentification locale : protéger console et VTY

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un projet GNS3 isolé, R1 et PC-A (VPCS) forment un réseau d'administration de documentation (`192.0.2.0/24`) ; la mission porte sur « authentification locale : protéger console et vty avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Appliquer un contrôle d’accès local aux lignes console et VTY et limiter l’administration distante au SSH depuis le sous-réseau d’administration du labo.

## Prérequis

Connaître IPv4, SSH et lignes Cisco; routeur IOS simulé avec support SSH. Générer les clés uniquement dans l’équipement jetable du laboratoire.

## Topologie isolée

R1 management `192.0.2.1/24`; PC-ADMIN `.10`; PC-TEST `.20`. Console de secours conservée. Le réseau management est un segment isolé sans routage vers l’extérieur.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
configure terminal
hostname R1-LAB
ip domain-name lab.example
username adminlab privilege 15 secret LAB-ChangeThis
crypto key generate rsa modulus 2048
ip ssh version 2
ip access-list standard MGMT-ONLY
 permit host 192.0.2.10
 deny any
line console 0
 login local
 exec-timeout 5 0
line vty 0 4
 login local
 transport input ssh
 access-class MGMT-ONLY in
 exec-timeout 5 0
end
```

## Validation

```text
show ip ssh
show users
show access-lists MGMT-ONLY
show running-config | section line vty
! Depuis PC-ADMIN: ouvrir SSH; depuis PC-TEST: confirmer le refus.
```

### Résultats attendus

PC-ADMIN accède par SSH avec `adminlab`; le PC-TEST est refusé par l’ACL. Telnet n’est pas accepté (`transport input ssh`). La console demeure accessible localement. Un IOSv peut ne pas proposer la génération RSA ou limiter les commandes: documenter l’image et ne pas neutraliser la console avant test.

## Livrable

Joindre configuration expurgée, résultat SSH autorisé/refusé et sorties show. Supprimer clés et compte après le labo; ne pas employer ces exemples sur équipement réel.

## Dépannage et remise à zéro

Vérifiez `show running-config | section aaa`, `show aaa servers` et `show users`; gardez la console locale ouverte durant les essais. L'absence de réponse du serveur dans une image IOSv sans service RADIUS/TACACS est une limite de plateforme, pas la preuve d'une erreur de secret. Rétablissez le login local de secours avant toute modification des VTY. Pour repartir proprement, restaurez le snapshot ou redémarrez sans sauvegarder.
