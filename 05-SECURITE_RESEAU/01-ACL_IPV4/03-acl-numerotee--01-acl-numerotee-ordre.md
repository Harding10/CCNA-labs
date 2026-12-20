**Niveau de difficulté : Junior**

# ACL IPv4 numérotée : ordre et refus implicite

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans une maquette GNS3 isolée sans connexion Cloud/NAT, R1 filtre uniquement le trafic entre PC-A (`192.0.2.10/24`) et les hôtes de test ; la mission porte sur « acl ipv4 numérotée : ordre et refus implicite et de confirmer les compteurs ACL ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Construire une ACL étendue numérotée à règles ordonnées et observer le refus implicite final; n’autoriser que les services nécessaires entre deux VLAN fictifs.

## Prérequis

Connaître IPv4, TCP/UDP, ports et passerelles. Packet Tracer ou GNS3; un routeur L3 et trois hôtes de test.

## Topologie isolée

R1 G0/0 = `192.0.2.1/24` (CLIENTS), G0/1 = `198.51.100.1/24` (SERVEURS). Client `.10`, serveur web `.20`, serveur SSH `.30`. Adresses de documentation uniquement.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
configure terminal
! ACL 101 : client .10 vers serveur web .20 en HTTP/HTTPS; DNS vers serveur .30
access-list 101 permit tcp host 192.0.2.10 host 198.51.100.20 eq 80
access-list 101 permit tcp host 192.0.2.10 host 198.51.100.20 eq 443
access-list 101 permit udp 192.0.2.0 0.0.0.255 host 198.51.100.30 eq 53
access-list 101 deny ip any any log
interface GigabitEthernet0/0
 ip access-group 101 in
end
```

## Validation

```text
show access-lists 101
show ip interface GigabitEthernet0/0
! Depuis le client, tester HTTP/HTTPS, DNS et un ping vers les serveurs.
```

### Résultats attendus

Les règles TCP/80, TCP/443 et UDP/53 correspondent au besoin; les autres paquets IP sont refusés par la règle explicite qui rend visible le comportement sinon implicite. Un ping est donc bloqué: ce résultat est attendu, pas un défaut de routage. `log` peut ne pas être simulé dans PT.

## Livrable

Fournir matrice source/destination/protocole/port/résultat, configuration, compteurs avant/après et justification du moindre privilège. Retirer l’ACL à la fin.

## Dépannage et remise à zéro

Vérifiez `show ip interface brief`, `show access-lists` et `show running-config | section interface`. Depuis les VPCS, comparez un flux censé être autorisé à un flux censé être bloqué; les compteurs ACL doivent évoluer sur la bonne liste. Si les compteurs restent à zéro, contrôlez l'interface, le sens `in/out`, l'ordre des règles et le `deny` implicite. Pour repartir proprement, restaurez un snapshot GNS3 ou redémarrez le routeur de lab sans sauvegarder.
