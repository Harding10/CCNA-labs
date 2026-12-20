**Niveau de difficulté : Intermédiaire**

# Lab 01 — Durcissement d’un équipement Cisco IOS

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un projet GNS3 isolé, R1 et PC-A (VPCS) forment un réseau d'administration de documentation (`192.0.2.0/24`) ; la mission porte sur « durcissement d’un équipement cisco ios avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

## Fiche du lab

- **Niveau :** Débutant
- **Durée :** 45 à 60 minutes
- **Scénario :** un routeur de maquette est administré depuis un petit réseau de gestion isolé. Seul le poste `192.0.2.10` doit pouvoir ouvrir une session SSH. Telnet et les services d’administration inutiles ne doivent pas être accessibles.
- **Objectifs :** créer un accès local de secours, activer SSHv2, restreindre les lignes VTY au poste de gestion, protéger la console, examiner les services et prouver les accès permis/refusés.
- **Matériel et prérequis :** un routeur IOS/IOS XE ou simulateur compatible, un poste d’administration et un second poste de test sur un réseau isolé ; notions d’IPv4 et de CLI IOS. Adapter les noms d’interfaces et les commandes aux capacités de l’image.

> **Sécurité :** lab uniquement sur matériel isolé. Les valeurs d’identifiants ci-dessous sont des marqueurs à remplacer par des secrets temporaires propres au lab ; ne pas les réutiliser ni publier leur valeur. Garder une session console ouverte pendant les essais distants.

## Topologie et adressage

```text
PC gestion 192.0.2.10/24 ── G0/0 [R1] G0/1 ── réseau de test 198.51.100.0/24
PC refusé  192.0.2.20/24 ──┘
R1 G0/0 : 192.0.2.1/24
```

Le deuxième PC peut être raccordé au même segment de gestion, mais il sert uniquement à confirmer le refus d’accès administratif.

## Étapes détaillées

1. **Sauvegarder et valider l’état initial.** Depuis la console, relever `show running-config`, `show ip interface brief` et `show ip ssh`. Noter l’état initial sans recopier de secret. Vérifier le ping entre le poste autorisé et `192.0.2.1`.
2. **Configurer l’interface et SSH.** Définir un nom d’équipement et un nom de domaine (nécessaires à la génération de clés RSA), créer un compte local avec un secret temporaire fort, puis générer une clé RSA de 2048 bits si l’image le permet.
3. **Restreindre le plan de gestion.** Créer une ACL standard autorisant uniquement `192.0.2.10`, l’appliquer en entrée sur les lignes VTY, imposer l’authentification locale et n’accepter que SSH.
4. **Protéger l’accès console.** Utiliser le compte local sur la console. Ajouter une bannière d’avertissement neutre, sans information sensible.
5. **Réduire les services inutiles.** Désactiver HTTP non chiffré si non requis. Examiner les services activés plutôt que de supprimer aveuglément une fonction dont le lab dépend.
6. **Tester avant toute sauvegarde.** Depuis le poste autorisé, ouvrir une nouvelle session SSH et vérifier la bannière. Depuis le poste refusé, tenter SSH et Telnet. Le ping peut rester possible : l’ACL VTY filtre l’administration, pas le trafic IP général.
7. **Vérifier et expurger.** Contrôler les lignes VTY, l’ACL, SSH et les services. Ne pas publier les sorties contenant des secrets. Ne pas sauvegarder les changements avant validation finale.

## Correction complète — exemple IOS

Les commandes RSA, HTTP et les plages de lignes disponibles varient selon l’image. Remplacer les marqueurs entre chevrons avant saisie.

```text
enable
configure terminal
hostname R1
ip domain-name lab.invalid
username admin-lab privilege 15 secret <SECRET_TEMPORAIRE_UNIQUE>
crypto key generate rsa modulus 2048
ip ssh version 2
!
interface GigabitEthernet0/0
 description RESEAU_DE_GESTION_ISOLE
 ip address 192.0.2.1 255.255.255.0
 no shutdown
!
ip access-list standard VTY-GESTION
 permit host 192.0.2.10
 deny any log
!
banner motd ^CAccès réservé au personnel autorisé. Toute activité peut être journalisée.^C
!
line console 0
 login local
 exec-timeout 5 0
!
line vty 0 4
 login local
 transport input ssh
 access-class VTY-GESTION in
 exec-timeout 5 0
!
no ip http server
end
```

Si l’équipement expose plus de cinq lignes VTY, appliquer les mêmes réglages à toutes les lignes utilisables (`line vty 0 15`, par exemple). Si `login local` sur la console ou `crypto key generate rsa modulus 2048` n’est pas reconnu, consulter l’aide IOS de cette image et conserver un accès console fonctionnel. `service password-encryption`, s’il est déjà activé, n’est qu’une obfuscation réversible de mots de passe de ligne ; ce n’est pas un substitut à `secret`.

### Vérification attendue

```text
show ip ssh
show access-lists VTY-GESTION
show running-config | section line
show running-config | include hostname|ip domain-name|ip http
show users
```

- Le poste `192.0.2.10` établit une nouvelle session SSH et s’authentifie avec le compte du lab.
- Le poste `192.0.2.20` ne peut pas ouvrir de session SSH ; le compteur de refus ACL augmente. Telnet échoue également car aucun transport Telnet n’est autorisé.
- Depuis une session console, l’administration reste possible.
- `show ip ssh` indique SSH version 2. Une réponse au ping de R1 n’invalide pas le filtrage VTY.

## Analyse positive / négative

| Essai | Résultat attendu | Interprétation |
|---|---|---|
| SSH du poste autorisé, bon compte | Réussi | SSH et authentification locale fonctionnent |
| SSH du poste autorisé, mauvais secret | Refusé | L’authentification échoue |
| SSH du poste non autorisé | Refusé avant l’invite de connexion | L’ACL VTY bloque l’adresse source |
| Telnet | Refusé | Les lignes VTY n’acceptent que SSH |
| Ping vers l’interface | Peut réussir | Ce lab ne bloque pas ICMP |

**Retour arrière :** depuis la console, si une configuration de départ a été sauvegardée, utiliser la fonction de restauration du simulateur ou recharger sans enregistrer la running-config. Sinon, retirer `access-class VTY-GESTION in`, l’ACL, le compte de test, la bannière et rétablir les lignes/services d’après les notes d’état initial. Ne supprimer la clé RSA qu’en cas de réinitialisation complète, après avoir confirmé l’accès console. Ne jamais effacer la configuration de démarrage d’un équipement qui n’est pas dédié au lab.

## Dépannage et remise à zéro

Vérifiez `show ip ssh`, `show crypto key mypubkey rsa`, `show users` et `show running-config | section line vty`. Testez uniquement depuis le VPCS d'administration isolé; gardez la console ouverte et confirmez que les VTY n'acceptent pas Telnet si le lab vise SSH seul. En cas de verrouillage, rétablissez l'accès par console ou restaurez le snapshot.
