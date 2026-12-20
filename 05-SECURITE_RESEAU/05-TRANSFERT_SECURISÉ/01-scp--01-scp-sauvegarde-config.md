**Niveau de difficulté : Intermédiaire**

# SCP : transférer une sauvegarde de configuration en lab

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un projet GNS3 isolé, R1 (IOSv) et SW1 (IOSvL2) forment le réseau d'administration de documentation (`192.0.2.0/24`); PC-A et le serveur Linux sont raccordés à ce LAN Cisco. La mission porte sur « scp : transférer une sauvegarde de configuration en lab avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Sauvegarder une configuration de test par SCP sur un serveur isolé, contrôler l’authentification et vérifier l’intégrité du fichier obtenu.

## Prérequis

Connaître SSH, fichiers et compte local. IOS/IOS XE simulé supportant SCP et une VM Linux avec OpenSSH/SCP dans GNS3; vérifier les fonctions de l’image.

## Topologie et adressage isolés

Dans GNS3, reliez R1 G0/0, le serveur Linux et PC-A (VPCS) à SW1 dans un seul LAN isolé. R1 `192.0.2.1/24`; serveur Linux `192.0.2.20/24`; PC admin `.10`. Le serveur Linux est uniquement le serveur SCP de cette maquette Cisco; il ne s'agit pas d'une variante locale. N'ajoutez aucune route par défaut vers l'extérieur. Le fichier de configuration doit être exclusivement synthétique.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
! Sur R1, configurer l'interface et vérifier le lien avant la copie
configure terminal
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
show ip interface brief
! Sur le serveur Linux: compte et dépôt dédiés au laboratoire
sudo useradd -m ccna-backup
sudo passwd ccna-backup
sudo install -d -o ccna-backup -g ccna-backup -m 700 /srv/ccna-backup
! Sur ce serveur jetable, limiter sshd à la source R1 (remplacer/modifier la directive existante):
AllowUsers ccna-backup@192.0.2.1
sudo sshd -t
sudo systemctl reload ssh
! Vérifier le ping depuis R1 vers le serveur avant le transfert
ping 192.0.2.20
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
