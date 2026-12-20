**Niveau de difficulté : Intermédiaire**

# Comptes locaux : secrets distincts et moindre privilège

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un projet GNS3 isolé, R1 et PC-A (VPCS) forment un réseau d'administration de documentation (`192.0.2.0/24`) ; la mission porte sur « comptes locaux : secrets distincts et moindre privilège avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Créer un compte local nominatif avec secret, un secret d’accès privilégié, et vérifier que les identifiants ne sont pas exposés dans la configuration lisible.

## Prérequis

Accès console à un routeur Cisco de simulation; connaître les différences entre `secret` et `password`. Ne pas réutiliser de mot de passe réel.

## Topologie isolée

R1 seul dans Packet Tracer/GNS3, console locale; PC-ADMIN optionnel. Équipement isolé, sans interface de gestion reliée à Internet.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
configure terminal
hostname R1-LAB
enable secret LAB-Enable-ChangeMe
username operateur privilege 1 secret LAB-User-ChangeMe
line console 0
 login local
 exec-timeout 5 0
 logging synchronous
end
write memory
```

## Validation

```text
show running-config | include username|enable secret|enable password
show running-config | section line con
! Déconnecter/reconnecter la console et valider le login local.
```

### Résultats attendus

Le login console demande le compte `operateur`; `enable` demande le secret privilégié. La configuration montre des formes hachées/masquées pour `secret`, pas les chaînes saisies. `service password-encryption` n’est pas un remplacement pour `secret` robuste. Les valeurs d’exemple sont réservées au labo et doivent être remplacées, jamais copiées en production.

## Livrable

Fournir sortie expurgée, tableau rôle/compte, test de connexion et test de privilège. Retirer le compte de labo et remplacer les secrets avant conservation du projet.

## Dépannage et remise à zéro

Vérifiez `show running-config | section aaa`, `show aaa servers` et `show users`; gardez la console locale ouverte durant les essais. L'absence de réponse du serveur dans une image IOSv sans service RADIUS/TACACS est une limite de plateforme, pas la preuve d'une erreur de secret. Rétablissez le login local de secours avant toute modification des VTY. Pour repartir proprement, restaurez le snapshot ou redémarrez sans sauvegarder.
