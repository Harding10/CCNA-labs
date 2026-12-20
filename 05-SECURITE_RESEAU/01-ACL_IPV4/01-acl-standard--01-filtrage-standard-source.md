**Niveau de difficulté : Junior**

# ACL standard : limiter les sources administrables

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans une maquette GNS3 isolée sans connexion Cloud/NAT, R1 filtre uniquement le trafic entre PC-A (`192.0.2.10/24`) et les hôtes de test ; la mission porte sur « acl standard : limiter les sources administrables et de confirmer les compteurs ACL ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Comprendre qu’une ACL standard filtre uniquement l’adresse source; limiter l’administration distante du routeur aux postes du VLAN d’administration.

## Prérequis

Notions IPv4, masque générique, interface L3 et IOS. Packet Tracer (routeur IOS) ou GNS3 avec deux routeurs et deux LAN.

## Topologie isolée

R1 possède l’adresse de gestion `192.0.2.1/24` sur G0/0; PC-ADMIN `192.0.2.10` et PC-TEST `192.0.2.20` sont dans le même VLAN d’administration. Utiliser uniquement des postes virtuels dans le projet isolé.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
configure terminal
! Sur R1 : interface de gestion et hôte d’administration prévu
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
! L’ACL standard est appliquée aux VTY, pas au trafic de transit
access-list 10 permit host 192.0.2.10
access-list 10 deny any
ip domain-name lab.example
username adminlab privilege 15 secret LAB-Admin-ChangeMe
crypto key generate rsa modulus 2048
ip ssh version 2
line vty 0 4
 login local
 transport input ssh
 access-class 10 in
end
write memory
```

## Validation

```text
show access-lists 10
show running-config | section line vty
show ip ssh
! Depuis PC-ADMIN, tester SSH vers 192.0.2.1; depuis PC-TEST, tester le refus.
```

### Résultats attendus

PC-ADMIN peut ouvrir une session SSH sur R1; PC-TEST est refusé par l’ACL standard appliquée en entrée des VTY. Le compteur de refus augmente et le routage des autres flux n’est pas modifié.

## Livrable

Joindre le schéma, la configuration, les résultats SSH autorisé/refusé et les compteurs ACL. Expliquer pourquoi une ACL standard filtre seulement la source et doit être appliquée au point de contrôle prévu. Retirer l’ACL des VTY et supprimer le compte/les clés de test ensuite.

## Dépannage et remise à zéro

Vérifiez `show ip interface brief`, `show access-lists` et `show running-config | section interface`. Depuis les VPCS, comparez un flux censé être autorisé à un flux censé être bloqué; les compteurs ACL doivent évoluer sur la bonne liste. Si les compteurs restent à zéro, contrôlez l'interface, le sens `in/out`, l'ordre des règles et le `deny` implicite. Pour repartir proprement, restaurez un snapshot GNS3 ou redémarrez le routeur de lab sans sauvegarder.
