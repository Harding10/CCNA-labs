**Niveau de difficulté : Avancé**

# Images IOS : vérifier provenance, somme et espace avant maintenance

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un projet GNS3 isolé, R1 et PC-A (VPCS) forment un réseau d'administration de documentation (`192.0.2.0/24`) ; la mission porte sur « images ios : vérifier provenance, somme et espace avant maintenance avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Établir une procédure de préparation défensive d’image logicielle: provenance, compatibilité, espace libre, checksum et validation hors production.

## Prérequis

Connaître flash, version IOS et sommes de contrôle. Routeur virtuel jetable (GNS3/EVE-NG) et fichier d’image fourni légalement par l’éditeur; aucune image ne doit être redistribuée.

## Topologie isolée

Un R1 hors ligne avec flash simulée; dépôt local isolé contenant un fichier d’essai légal et sa somme publiée par l’éditeur. Aucun transfert vers un équipement réel.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
! Examiner avant toute modification
show version
show file systems
dir flash:
! Exemple après dépôt autorisé de l’image sur l’équipement de test
verify /sha256 flash:ios-lab-image.bin
! Comparer manuellement toute la valeur affichée à la somme du portail officiel,
! récupérée séparément; ne pas inventer ni remplacer la somme de référence.
show boot
show running-config | include boot system
```

## Validation

```text
show version
show file systems
dir flash:
verify /sha256 flash:ios-lab-image.bin
show boot
```

### Résultats attendus

Le modèle/version/ressources sont documentés et l’espace libre est suffisant avant toute installation. La somme calculée correspond exactement à la référence officielle de l’éditeur; si différente, l’image est mise en quarantaine et n’est jamais démarrée. La syntaxe SHA-256 dépend du matériel/IOS; utiliser la méthode approuvée par l’éditeur si indisponible.

## Livrable

Livrer une fiche de changement avec source officielle, nom/version, compatibilité, taille/espace, somme de référence et calculée, décision go/no-go, sauvegarde et retour arrière. Ne modifier ni boot variable ni image de production.

## Vérification pratique non destructive sur IOSv dans GNS3

1. Démarrez un routeur IOSv seul dans un projet GNS3 isolé; aucune mise à niveau ni connexion Internet n'est nécessaire.
2. Depuis le CLI, lancez `show version` puis `dir flash:`. Relevez le nom du fichier image réellement présent et le chemin actif indiqué par `show version`.
3. Si le fichier est accessible dans `flash:` et que la commande est offerte par l'image, lancez `verify /md5 flash:<nom-image>` en remplaçant le placeholder par le nom relevé. Comparez la somme obtenue à une somme publiée par la source autorisée de cette même image; ne déduisez pas l'authenticité d'une somme calculée sans référence.
4. Relancez `show version` pour confirmer que cette vérification n'a pas modifié l'image ni l'image en cours d'exécution.

**Attendu :** `verify` affiche une somme de contrôle et termine sans erreur si le fichier est lisible; le hash ne prouve l'intégrité que s'il correspond à une référence fiable. Les systèmes de fichiers, la commande `verify /md5` et le chemin varient entre IOS/IOSv/IOSvL2. Si aucun fichier image n'est exposé dans `flash:`, consignez cette limite et ne remplacez pas l'image dans ce lab.

**Dépannage / remise :** vérifiez le chemin exact avec `dir flash:` et l'aide `verify ?`; n'utilisez aucune commande `delete`, `format` ou `boot system` pour ce test. Il n'y a rien à réinitialiser; fermez le projet ou restaurez le snapshot.

## Dépannage et remise à zéro

Vérifiez `show ip ssh`, `show version`, `dir flash:` et les destinations proposées par `copy ?`; les fonctions SSH/SCP et systèmes de fichiers diffèrent suivant l'image. Une option absente signifie que le transfert concerné n'est pas testable avec cette image. N'écrivez pas de fichier hors de la maquette. Restaurer un snapshot remet l'état initial.
