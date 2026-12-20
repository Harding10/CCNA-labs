**Niveau de difficulté : Avancé**

# AAA avec RADIUS : serveur de test et repli local

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un projet GNS3 isolé, R1 et PC-A (VPCS) forment un réseau d'administration de documentation (`192.0.2.0/24`) ; la mission porte sur « aaa avec radius : serveur de test et repli local avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Configurer l’authentification AAA centralisée avec un serveur RADIUS simulé et un repli local d’urgence, puis valider les deux états sans bloquer la console.

## Prérequis

Notions AAA, UDP/1812 et route IP. IOS supportant RADIUS et un serveur AAA virtuel/dédié dans GNS3; identifiants et secret exclusivement fictifs.

## Topologie isolée

R1 `192.0.2.1/24`; serveur AAA `192.0.2.20`; poste admin `.10`; réseau management isolé. Console physique/simulée conservée hors méthode AAA distante.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
! Créer d’abord un utilisateur fictif sur le serveur RADIUS: netadmin-lab
configure terminal
username secours privilege 15 secret LAB-Local-ChangeMe
aaa new-model
radius server LAB-RADIUS
 address ipv4 192.0.2.20 auth-port 1812 acct-port 1813
 key 0 LAB-Shared-Key-Replace
exit
aaa group server radius LAB-GROUP
 server name LAB-RADIUS
exit
aaa authentication login VTY group LAB-GROUP local
line vty 0 4
 login authentication VTY
 transport input ssh
end
```

## Validation

```text
show aaa servers
show running-config | section aaa
show radius statistics
show users
! Tester d’abord netadmin-lab; après validation, arrêter uniquement le service RADIUS de la maquette et tester secours.
```

### Résultats attendus

Lorsque le serveur est disponible, un compte fictif valide s’authentifie via RADIUS. Quand le serveur de test est injoignable, le mécanisme `local` permet le compte secours. La console reste accessible. Certains IOS utilisent l’ancienne syntaxe `radius-server host`; adapter à l’image. `key 0` attend ici un secret fictif en clair dans la commande: ne pas le partager ni réutiliser.

## Livrable

Joindre topologie, méthode serveur/locale, test avant/après arrêt contrôlé du service AAA, logs et sortie show expurgés. Rétablir le serveur et enlever la config AAA; vérifier le login console.

## Dépannage et remise à zéro

Vérifiez `show running-config | section aaa`, `show aaa servers` et `show users`; gardez la console locale ouverte durant les essais. L'absence de réponse du serveur dans une image IOSv sans service RADIUS/TACACS est une limite de plateforme, pas la preuve d'une erreur de secret. Rétablissez le login local de secours avant toute modification des VTY. Pour repartir proprement, restaurez le snapshot ou redémarrez sans sauvegarder.
