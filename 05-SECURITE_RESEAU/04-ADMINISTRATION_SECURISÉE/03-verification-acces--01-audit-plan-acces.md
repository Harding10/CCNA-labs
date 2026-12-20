**Niveau de difficulté : Intermédiaire**

# Vérifier et durcir les chemins d’administration

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un projet GNS3 isolé, R1 et PC-A (VPCS) forment un réseau d'administration de documentation (`192.0.2.0/24`) ; la mission porte sur « vérifier et durcir les chemins d’administration avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Réaliser une vérification défensive des services de gestion activés et de leur exposition dans une maquette, puis appliquer une politique minimale SSH/ACL/délai.

## Prérequis

Connaître SSH, VTY, ACL et commandes `show`. Routeur/switch IOS simulé, accès console maintenu.

## Topologie isolée

R1 management `192.0.2.1/24`, PC-ADMIN `.10`, PC-TEST `.20`; console locale comme accès de secours. Aucun scan réseau: les vérifications sont la lecture de configuration et les connexions SSH ciblées depuis les deux hôtes de test.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
! Mesure initiale en lecture seule
show ip ssh
show control-plane host open-ports
show running-config | section line vty
! Durcissement sur l’équipement jetable
configure terminal
ip domain-name lab.example
username adminlab privilege 15 secret LAB-ChangeThis
crypto key generate rsa modulus 2048
ip ssh version 2
ip access-list standard MGMT-ONLY
 permit host 192.0.2.10
 deny any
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
show control-plane host open-ports
show running-config | section line vty
show access-lists MGMT-ONLY
! Tests ciblés: SSH depuis .10 accepté; SSH depuis .20 refusé; Telnet non configuré.
```

### Résultats attendus

La configuration VTY n’accepte que SSH, une origine admin autorisée et une session inactive expire après 5 minutes. Les ports de contrôle affichés peuvent varier avec l’image. Les résultats documentent uniquement l’équipement de labo; aucune recherche de services sur d’autres hôtes n’est demandée.

## Livrable

Fournir tableau avant/après des services et lignes VTY, sorties expurgées, résultats des deux connexions ciblées et plan de retour arrière. Ne pas enregistrer d’identifiants/clefs dans le livrable.

## Dépannage et remise à zéro

Vérifiez `show ip ssh`, `show crypto key mypubkey rsa`, `show users` et `show running-config | section line vty`. Testez uniquement depuis le VPCS d'administration isolé; gardez la console ouverte et confirmez que les VTY n'acceptent pas Telnet si le lab vise SSH seul. En cas de verrouillage, rétablissez l'accès par console ou restaurez le snapshot.
