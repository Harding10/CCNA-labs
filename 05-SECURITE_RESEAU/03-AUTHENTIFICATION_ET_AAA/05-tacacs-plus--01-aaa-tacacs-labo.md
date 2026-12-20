**Niveau de difficulté : Avancé**

# AAA avec TACACS+ : autorisation administrative de laboratoire

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un projet GNS3 isolé, R1 et PC-A (VPCS) forment un réseau d'administration de documentation (`192.0.2.0/24`) ; la mission porte sur « aaa avec tacacs+ : autorisation administrative de laboratoire avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Configurer TACACS+ pour l’authentification et observer les différences de gestion des sessions/commandes avec un repli local documenté.

## Prérequis

Notions AAA, TCP/49 et IOS AAA. Serveur TACACS+ virtuel dans une maquette GNS3; compte de test et clé fictive uniquement.

## Topologie isolée

R1 `192.0.2.1/24`, serveur TACACS+ `192.0.2.30`, client admin `.10`, console locale de secours. Segment isolé non routé vers le réseau de production.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
configure terminal
username secours privilege 15 secret LAB-Local-ChangeMe
aaa new-model
tacacs server LAB-TACACS
 address ipv4 192.0.2.30
 key 0 LAB-TACACS-KEY
exit
aaa group server tacacs+ LAB-GROUP
 server name LAB-TACACS
exit
aaa authentication login VTY group LAB-GROUP local
! Autorisation EXEC via le même groupe; vérifier la compatibilité serveur/IOS
aaa authorization exec VTY group LAB-GROUP local
line vty 0 4
 login authentication VTY
 authorization exec VTY
 transport input ssh
end
```

## Validation

```text
show running-config | section aaa
show tacacs
show users
show logging
! Effectuer un login SSH valide puis un échec attendu; garder console ouverte.
```

### Résultats attendus

Le compte fictif défini sur le serveur est authentifié et l’EXEC autorisé selon le profil; le compte local secours est retenu lorsque le service est indisponible, si le serveur/IOS renvoie un état permettant le repli. La prise en charge des commandes d’autorisation varie. Ne jamais fermer la seule session console durant les essais.

## Livrable

Livrer matrice fonction (authentification/autorisation/comptabilisation), config expurgée, preuve d’un login valide et du repli, ainsi que version IOS/serveur. Revenir à la configuration initiale.

## Dépannage et remise à zéro

Vérifiez `show running-config | section aaa`, `show aaa servers` et `show users`; gardez la console locale ouverte durant les essais. L'absence de réponse du serveur dans une image IOSv sans service RADIUS/TACACS est une limite de plateforme, pas la preuve d'une erreur de secret. Rétablissez le login local de secours avant toute modification des VTY. Pour repartir proprement, restaurez le snapshot ou redémarrez sans sauvegarder.
