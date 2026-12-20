**Niveau de difficulté : Avancé**

# Lab 06 — Authentification AAA et récupération

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>

## Scénario

Dans un projet GNS3 isolé, R1 et PC-A (VPCS) forment un réseau d'administration de documentation (`192.0.2.0/24`) ; la mission porte sur « authentification aaa et récupération avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

## Fiche du lab

- **Durée :** 75 à 100 minutes
- **Scénario :** administrer en SSH un routeur isolé avec authentification centralisée lorsqu’un serveur AAA est joignable, et un compte local de secours en cas d’absence de réponse.
- **Objectifs :** configurer une liste AAA, un serveur TACACS+ ou RADIUS de test, une autorisation exec et un accounting disponibles sur l’image ; vérifier l’accès accepté, refusé et le comportement lors d’une panne serveur.
- **Matériel et prérequis :** routeur IOS/IOS XE, poste d’administration, console maintenue ouverte, réseau isolé et serveur AAA ; notions de CLI IOS et SSH. Solution reproductible simple : un Server-PT dans Packet Tracer avec service AAA/RADIUS, ou un serveur TACACS+ dédié dans GNS3. Vérifier les commandes supportées par l’image.

> **Précaution anti-verrouillage :** garder une session console et ne pas fermer la session d’administration courante avant qu’une seconde session SSH ait réussi. Configurer un compte local de secours, tester la méthode d’authentification avant de l’appliquer aux lignes, et n’enregistrer qu’après validation. Les exemples ci-dessous sont des modèles ; remplacer les marqueurs par les valeurs de lab.

## Topologie de test

```text
PC admin 192.0.2.20/24 ──┬── R1 G0/0 192.0.2.1/24
Server-PT AAA 192.0.2.10/24 ─┘
```

Le compte local et le serveur AAA sont testés contre R1. Utiliser une image/maquette sur laquelle SSH fonctionne ; le routeur doit déjà avoir une clé SSH, un compte local et les VTY limitées à SSH (le Lab 01 fournit cette base). Le serveur et le poste sont sur le même réseau isolé.

## Étapes détaillées

1. Dans Packet Tracer, placer un routeur, un poste d’administration et un Server-PT dans un LAN de gestion isolé. Configurer leurs adresses et vérifier le ping. Dans GNS3, câbler le serveur AAA de test de la même façon.
2. Vérifier en console la version IOS et les commandes (`aaa ?`, `radius server ?` ou `tacacs server ?`). Sauvegarder la configuration initiale. Garder la console ouverte jusqu’à la fin.
3. Créer un compte local de secours et établir une première connexion SSH avec la méthode locale. N’activer SSH que si le routeur et le client le prennent en charge ; sinon valider l’authentification par console pendant la préparation.
4. Sur le Server-PT, ouvrir **Services > AAA**, activer le service RADIUS, définir un client réseau avec l’adresse IP du routeur et une clé temporaire identique à la clé RADIUS du routeur. Créer un utilisateur autorisé et un utilisateur avec un mot de passe erroné/absent. Ne pas utiliser de secret de production.
5. Configurer le routeur avec la correction RADIUS ci-dessous et appliquer la liste nommée aux lignes VTY. Depuis le poste, ouvrir une **nouvelle** session SSH. Tester séparément l’utilisateur AAA autorisé et l’utilisateur refusé ; relever le journal du serveur.
6. Vérifier l’autorisation exec et l’accounting si le serveur et l’image les prennent en charge. Pour RADIUS, le résultat de connexion peut être vérifié dans **Services > AAA** ou dans les statistiques IOS ; la comptabilisation de commandes n’est pas garantie par tous les serveurs.
7. Couper le service AAA du Server-PT (ou déconnecter son interface) pour simuler une absence de réponse. Depuis une autre session, tester le compte local de secours. Réactiver le service et tester de nouveau le compte central. Un rejet explicite du serveur doit rester un refus, et ne doit pas être traité comme une panne déclenchant automatiquement le repli local.
8. Revenir à la console, restaurer la configuration initiale ou retirer le serveur de test, puis supprimer identifiants/clé de lab et expurger les secrets des preuves.

## Manipulation de contrôle

| Action effectuée | Vérification immédiate |
|---|---|
| Connexion avec compte AAA valide | Nouvelle session SSH ouverte et acceptée |
| Connexion avec compte invalide | Session refusée et événement de rejet visible côté serveur |
| Commande non autorisée, si une politique de commande est définie | Refus observé dans IOS/serveur |
| Arrêt du service AAA | Échec de la tentative centrale après temporisation |
| Connexion avec compte local en cas d’absence de réponse | Accès de secours fonctionnel |
| Réactivation du serveur | Compte central de nouveau accepté |

Ne pas confondre une panne (aucune réponse) avec une authentification explicitement refusée par le serveur. Dans une liste IOS se terminant par `local`, le comportement de repli dépend du type de réponse et de la version.

## Correction complète — méthode locale de secours

Exemple IOS à adapter ; remplacer les valeurs entre chevrons avant saisie.

```text
configure terminal
username admin-secours privilege 15 secret <SECRET_LOCAL_UNIQUE>
aaa new-model
aaa authentication login VTY-LOGIN local
!
line console 0
 login local
 exec-timeout 5 0
!
line vty 0 4
 login authentication VTY-LOGIN
 transport input ssh
 exec-timeout 5 0
end
```

Cette méthode active AAA et utilise l’utilisateur local pour la connexion VTY. Confirmer que SSH et une clé serveur sont déjà opérationnels et ne pas retirer un contrôle d’accès VTY existant sans l’avoir évalué. Sur certaines images, l’ordre ou la disponibilité des commandes diffère.

## Correction complète — RADIUS dans Packet Tracer ou IOS compatible

Sur le Server-PT, saisir l’adresse du routeur comme client AAA et utiliser une clé temporaire correspondant à `<CLE_RADIUS_LAB>`. Configurer deux utilisateurs depuis l’onglet AAA : un compte autorisé avec mot de passe valide, et un compte de test qui n’existe pas (pour le refus). L’adresse d’exemple du serveur est `198.51.100.10`; remplacer-la si le lab utilise un autre plan.

```text
configure terminal
username admin-secours privilege 15 secret <SECRET_LOCAL_UNIQUE>
aaa new-model
radius server AAA-LAB
 address ipv4 198.51.100.10 auth-port 1812 acct-port 1813
 key <CLE_RADIUS_LAB>
aaa authentication login VTY-LOGIN group radius local
aaa authorization exec VTY-EXEC group radius local
aaa accounting exec VTY-ACCT start-stop group radius
!
line vty 0 4
 login authentication VTY-LOGIN
 authorization exec VTY-EXEC
 accounting exec VTY-ACCT
 transport input ssh
 exec-timeout 5 0
end
```

Cette syntaxe moderne `radius server` est absente de certaines anciennes images. Pour Packet Tracer ou IOS plus ancien, l’équivalent souvent accepté est `radius-server host 198.51.100.10 auth-port 1812 acct-port 1813 key <CLE_RADIUS_LAB>` ; ne saisir qu’une forme reconnue par la plateforme. L’option d’autorisation exec peut nécessiter un attribut de service approprié sur le serveur ; retirez-la pour une première validation si le serveur ne sait pas la fournir, puis notez le test d’autorisation comme non pris en charge.

Test depuis le poste d’administration : `ssh -l <UTILISATEUR_AAA> 192.0.2.1` (ou lancer le client SSH du simulateur), puis recommencer avec le compte inconnu. Faire les tests depuis une seconde session afin de préserver la console et l’accès en cours.

## Correction complète — TACACS+ représentatif

Alternative pour un serveur TACACS+ de lab compatible. Utiliser une adresse et un secret partagés **uniquement dans le réseau isolé**. Le secret doit correspondre exactement à celui du serveur ; ne pas le placer dans une fiche de rendu.

```text
configure terminal
username admin-secours privilege 15 secret <SECRET_LOCAL_UNIQUE>
aaa new-model
!
tacacs server AAA-LAB
 address ipv4 198.51.100.10
 key <SECRET_PARTAGE_TACACS>
!
aaa authentication login VTY-LOGIN group tacacs+ local
aaa authorization exec VTY-EXEC group tacacs+ local
aaa accounting exec VTY-ACCT start-stop group tacacs+
!
line console 0
 login local
 exec-timeout 5 0
!
line vty 0 4
 login authentication VTY-LOGIN
 authorization exec VTY-EXEC
 accounting exec VTY-ACCT
 transport input ssh
 exec-timeout 5 0
end
```

Selon la version, IOS peut exiger une forme TACACS+ historique ou des paramètres supplémentaires ; `key` peut afficher/sauvegarder le secret différemment selon les options de chiffrement de configuration. Vérifier `tacacs server ?`, la documentation de l’image et les journaux côté serveur. Les attributs d’autorisation exec doivent être configurés sur le serveur si cette autorisation est activée ; sans réponse conforme, l’accès peut échouer même si l’authentification réussit.

La méthode exacte dépend des versions et du serveur (administration d’équipement ou accès réseau) ; valider le profil, les attributs et les tests sur la maquette avant de compter sur l’autorisation ou l’accounting.

## Vérification positive / négative

| Essai | Résultat attendu |
|---|---|
| Compte AAA autorisé, nouvelle connexion SSH | Authentification réussie ; niveau/autorisation prévu visible |
| Compte inconnu ou secret erroné | Refus ; événement visible dans les journaux du serveur/équipement |
| Commande hors autorisation | Refus si la politique d’autorisation par commande le prévoit |
| Serveur AAA indisponible, compte local de secours | Accès local possible si l’image applique le repli en l’absence de réponse |
| Serveur AAA répond par un rejet explicite | Rejet maintenu ; le compte local n’est pas une façon de contourner ce refus |
| Console locale | Accès de récupération disponible |

Contrôles IOS indicatifs : `show running-config | section aaa`, `show running-config | section line`, `show users`, `show aaa servers` (si pris en charge), `show tacacs` ou `show radius statistics` selon l’image. Sur Packet Tracer, consulter les événements du service AAA dans la fenêtre Server-PT. Ne pas partager les sorties contenant des clés, comptes ou secrets. Documenter anonymement le résultat et les événements.

**Retour arrière :** depuis la console, rétablir les lignes VTY avec une méthode locale fonctionnelle, retirer les références aux listes AAA de test, puis supprimer serveur et méthodes nommés uniquement après confirmation. Conserver un compte de secours et la session console jusqu’à la validation finale.

## Dépannage et remise à zéro

Vérifiez `show running-config | section aaa`, `show aaa servers` et `show users`; gardez la console locale ouverte durant les essais. L'absence de réponse du serveur dans une image IOSv sans service RADIUS/TACACS est une limite de plateforme, pas la preuve d'une erreur de secret. Rétablissez le login local de secours avant toute modification des VTY. Pour repartir proprement, restaurez le snapshot ou redémarrez sans sauvegarder.
