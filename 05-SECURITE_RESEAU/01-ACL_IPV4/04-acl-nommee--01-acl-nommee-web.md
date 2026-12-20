**Niveau de difficulté : Junior**

# ACL étendue nommée : politique lisible et maintenable

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans une maquette GNS3 isolée sans connexion Cloud/NAT, R1 filtre uniquement le trafic entre PC-A (`192.0.2.10/24`) et les hôtes de test ; la mission porte sur « acl étendue nommée : politique lisible et maintenable et de confirmer les compteurs ACL ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Créer une ACL nommée, ordonner ses règles et modifier proprement une exception sans ouvrir tout le trafic.

## Prérequis

Connaître TCP/UDP et le fonctionnement d’une ACL entrante. Routeur IOS simulé, client et serveur dans Packet Tracer/GNS3.

## Topologie isolée

R1 G0/0 = `192.0.2.1/24` (CLIENT), G0/1 = `198.51.100.1/24` (APP). Client `192.0.2.10`; serveur web `198.51.100.20` avec HTTP/HTTPS et résolveur de test `198.51.100.53`.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
configure terminal
ip access-list extended WEB-CLIENT
 10 remark Autoriser uniquement le web vers APP
 20 permit tcp host 192.0.2.10 host 198.51.100.20 eq 80
 30 permit tcp host 192.0.2.10 host 198.51.100.20 eq 443
 40 deny ip any any log
interface GigabitEthernet0/0
 ip access-group WEB-CLIENT in
end
! Changement contrôlé : ajouter une règle de DNS vers le résolveur de test
configure terminal
ip access-list extended WEB-CLIENT
 25 permit udp host 192.0.2.10 host 198.51.100.53 eq 53
end
```

## Validation

```text
show ip access-lists WEB-CLIENT
show running-config | section ip access-list
show ip interface GigabitEthernet0/0
```

### Résultats attendus

Les lignes 20 et 30 autorisent seulement les deux ports web vers l’hôte prévu; les règles numérotées gardent un ordre prévisible. La ligne 25 apparaît avant 30 et permet uniquement DNS à l’adresse .53. Tout autre trafic est refusé.

## Livrable

Livrer ACL commentée, tableau de tests positif/négatif et sortie `show ip access-lists`. Mentionner les différences de support de séquence/remark selon IOS; nettoyer par `no ip access-list extended WEB-CLIENT` après retrait de l’interface.

## Dépannage et remise à zéro

Vérifiez `show ip interface brief`, `show access-lists` et `show running-config | section interface`. Depuis les VPCS, comparez un flux censé être autorisé à un flux censé être bloqué; les compteurs ACL doivent évoluer sur la bonne liste. Si les compteurs restent à zéro, contrôlez l'interface, le sens `in/out`, l'ordre des règles et le `deny` implicite. Pour repartir proprement, restaurez un snapshot GNS3 ou redémarrez le routeur de lab sans sauvegarder.
