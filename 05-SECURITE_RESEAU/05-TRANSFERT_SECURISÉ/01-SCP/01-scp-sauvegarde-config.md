**Niveau de difficulté : Intermédiaire**

# SCP : transférer une sauvegarde de configuration en lab


## Scénario

Dans un projet GNS3 isolé, R1 et PC-A (VPCS) forment un réseau d'administration de documentation (`192.0.2.0/24`) ; la mission porte sur « scp : transférer une sauvegarde de configuration en lab avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Sauvegarder une configuration de test par SCP sur un serveur isolé, contrôler l’authentification et vérifier l’intégrité du fichier obtenu.

## Prérequis

Connaître SSH, fichiers et compte local. IOS/IOS XE simulé supportant SCP et une VM Linux avec OpenSSH/SCP dans GNS3; vérifier les fonctions de l’image.

## Topologie isolée

R1 `192.0.2.1/24`; serveur Linux `192.0.2.20/24`; PC admin `.10`. Segment privé d’émulation, sans route par défaut extérieure. Fichier de config exclusivement synthétique.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
! Sur le serveur Linux: compte et dépôt dédiés au laboratoire
sudo useradd -m ccna-backup
sudo passwd ccna-backup
sudo install -d -o ccna-backup -g ccna-backup -m 700 /srv/ccna-backup
! Sur ce serveur jetable, limiter sshd à la source R1 (remplacer/modifier la directive existante):
AllowUsers ccna-backup@192.0.2.1
sudo sshd -t
sudo systemctl reload ssh
! Depuis la console IOS, lancer la copie vers le serveur; saisir le secret au prompt
copy running-config scp://ccna-backup@192.0.2.20/srv/ccna-backup/R1-lab.cfg
! Sur Linux, vérifier seulement le fichier de ce lab:
ls -l /srv/ccna-backup/R1-lab.cfg
sha256sum /srv/ccna-backup/R1-lab.cfg
```

## Validation

```text
show ip ssh
! Sur Linux: vérifier propriété/droits et comparer la somme après une seconde copie contrôlée.
```

### Résultats attendus

La copie aboutit par SSH, le fichier appartient au compte de dépôt et la somme SHA-256 reste identique entre lectures inchangées. Le transfert échoue si le service/route/identifiants sont erronés; aucune valeur secrète réelle ne doit apparaître dans le fichier de démonstration. La syntaxe précise de `copy scp:` dépend de l’IOS.

## Livrable

Livrer commandes, permissions du fichier, SHA-256 et résultat de restauration en lecture seule; masquer les secrets. Supprimer le compte et le fichier de test après validation.

## Dépannage et remise à zéro

Vérifiez `show ip ssh`, `show version`, `dir flash:` et les destinations proposées par `copy ?`; les fonctions SSH/SCP et systèmes de fichiers diffèrent suivant l'image. Une option absente signifie que le transfert concerné n'est pas testable avec cette image. N'écrivez pas de fichier hors de la maquette. Restaurer un snapshot remet l'état initial.
