**Niveau de difficulté : Intermédiaire**

# Lab 05 — SSH et transfert de fichiers

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un projet GNS3 isolé, R1 et PC-A (VPCS) forment un réseau d'administration de documentation (`192.0.2.0/24`) ; la mission porte sur « ssh et transfert de fichiers avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

## Mission

- **Difficulté :** intermédiaire · **Durée :** 60–75 min
- **Scénario :** une personne d'administration doit gérer un routeur et échanger un fichier de test depuis un LAN réservé.
- **Mission :** autoriser SSH depuis un poste, refuser un second poste, puis copier un fichier synthétique sur SCP. Tester FTP/TFTP uniquement dans la topologie isolée.
- **Matériel :** Packet Tracer ou GNS3, routeur IOS, deux postes et serveur Linux (ou serveur PT).
- **Sécurité de la manip :** le LAN de gestion doit rester isolé. Tous les secrets sont des placeholders à remplacer localement par des valeurs jetables; aucune configuration réelle ni aucun fichier sensible ne doit être transféré via FTP/TFTP.

## Topologie

`R1 — switch de gestion — serveur de transfert / PC-ADMIN / PC-REFUSE`

| Équipement | Adresse |
|---|---|
| R1 G0/0 | `192.168.40.1/24` |
| Serveur | `192.168.40.10/24` |
| PC-ADMIN autorisé | `192.168.40.20/24` |
| PC-REFUSE | `192.168.40.21/24` |

## Manipulations

1. Configurer le LAN isolé, le compte fictif et SSHv2 sur R1.
2. Tester l'accès depuis PC-ADMIN puis le refus depuis PC-REFUSE.
3. Transférer un fichier synthétique par SCP et vérifier son empreinte.
4. Si souhaité, tester FTP/TFTP sur le même LAN sans utiliser de fichier de configuration.
5. Désactiver les services non sécurisés et supprimer les fichiers/comptes de test.

## Configuration Cisco IOS

Remplacez les placeholders avant saisie par des secrets aléatoires propres au lab. N'enregistrez pas ces valeurs dans le compte rendu ni dans un script partagé.

```text
enable
configure terminal
hostname R1-LAB
ip domain-name lab.test
username LAB-ADMIN privilege 15 secret <LOCAL_SECRET_PLACEHOLDER>
interface GigabitEthernet0/0
 description GESTION-LAB-ISOLE
 ip address 192.168.40.1 255.255.255.0
 no shutdown
exit
ip access-list standard VTY-ADMIN
 permit host 192.168.40.20
exit
crypto key generate rsa modulus 2048
ip ssh version 2
ip ssh time-out 60
ip ssh authentication-retries 3
line vty 0 15
 login local
 transport input ssh
 access-class VTY-ADMIN in
end
```

Si l'image IOS utilise un autre nombre de lignes VTY ou demande interactivement la taille RSA, adapter à l'aide de `line vty ?` et `crypto key generate rsa ?`. Dans Packet Tracer, activer SSH sur R1 depuis la CLI selon les commandes supportées par cette version.

## Serveur SCP Linux

Configurer le serveur en `192.168.40.10/24`, rester sur le réseau interne GNS3 et installer OpenSSH seulement s'il est absent :

```sh
sudo apt-get update
sudo apt-get install -y openssh-server
sudo adduser LAB-TRANSFER
```

Définir un mot de passe jetable au prompt interactif. Créer le dossier de dépôt :

```sh
sudo install -d -o LAB-TRANSFER -g LAB-TRANSFER -m 700 /home/LAB-TRANSFER/backup
sudo systemctl enable --now ssh
```

Depuis `PC-ADMIN`, créer un fichier de test qui ne contient aucun secret :

```sh
printf 'CCNA-SCP-LAB-SYNTHETIC\n' > lab-test.txt
sha256sum lab-test.txt
scp lab-test.txt LAB-TRANSFER@192.168.40.10:backup/
```

Confirmer l'empreinte de clé d'hôte sur le réseau de lab et saisir le mot de passe au prompt (ne pas le mettre dans l'URI/la commande). Sur le serveur :

```sh
sudo -u LAB-TRANSFER ls -l /home/LAB-TRANSFER/backup/
sha256sum /home/LAB-TRANSFER/backup/lab-test.txt
```

Pour un essai d'export IOS facultatif, lancer `copy running-config scp:` et renseigner l'adresse/compte aux prompts si cette image le permet. N'utiliser qu'un routeur jetable; une running-config peut contenir des éléments d'authentification même si certains sont hachés. Si IOS n'implémente pas le client SCP, le transfert du fichier synthétique avec `scp` ci-dessus valide le service.

## Tests SSH et filtrage VTY

Depuis le poste autorisé :

```sh
ssh -o PreferredAuthentications=password -o PubkeyAuthentication=no \
  -l LAB-ADMIN 192.168.40.1
```

La connexion doit réussir après saisie du secret jetable. Depuis `192.168.40.21`, exécuter la même commande : elle doit être refusée. Une tentative Telnet vers R1 ne doit pas ouvrir de session.

Sur R1, vérifier :

```text
show ip ssh
show users
show access-lists VTY-ADMIN
show running-config | section line vty
```

Ne pas publier de sortie qui révèle utilisateurs, secrets ou paramètres SSH.

## FTP/TFTP — essai facultatif strictement isolé

À exécuter seulement sur un LAN virtuel sans passerelle vers un réseau extérieur. Dans Packet Tracer, activer FTP/TFTP dans **Services** du serveur, puis utiliser seulement les fichiers synthétiques déjà présents. Pour un test GNS3 reproductible sur le serveur Linux :

```sh
sudo apt-get update
sudo apt-get install -y vsftpd ftp tftpd-hpa tftp-hpa
printf 'CCNA-FTP-TFTP-LAB-SYNTHETIC\n' | sudo tee /home/LAB-TRANSFER/backup/lab-test.txt >/dev/null
sudo chown LAB-TRANSFER:LAB-TRANSFER /home/LAB-TRANSFER/backup/lab-test.txt
```

Dans `/etc/vsftpd.conf`, régler les lignes suivantes (désactiver `listen_ipv6` si elle est active) :

```text
listen=YES
anonymous_enable=NO
local_enable=YES
write_enable=NO
chroot_local_user=YES
allow_writeable_chroot=YES
local_root=/home/LAB-TRANSFER/backup
```

Redémarrer FTP : `sudo systemctl restart vsftpd`. Pour TFTP, créer `/srv/tftp/lab-test.txt` avec le texte synthétique ci-dessus, propriété `root:root`, fichier mode `644`, dossier mode `755`. Dans `/etc/default/tftpd-hpa`, régler :

```text
TFTP_USERNAME="tftp"
TFTP_DIRECTORY="/srv/tftp"
TFTP_ADDRESS="192.168.40.10:69"
TFTP_OPTIONS="--secure"
```

Puis `sudo systemctl restart tftpd-hpa`. Cela expose un service de lecture seule sur le LAN virtuel; ne pas relier ce LAN à un réseau tiers.

Depuis un client Linux isolé :

```sh
ftp 192.168.40.10
# Au prompt FTP : nom LAB-TRANSFER, mot de passe jetable, puis :
get lab-test.txt
bye
sha256sum lab-test.txt
tftp 192.168.40.10 -c get lab-test.txt
cat lab-test.txt
```

Pour FTP, répondre au prompt avec un secret de lab (jamais un secret réel). Pour TFTP, vérifier la ligne synthétique reçue. Le transfert TFTP ne demande pas d'identifiant; limiter son écoute au réseau isolé et arrêter le service après l'essai.

Si l'image IOS sait effectuer une copie de fichier, `copy tftp:` ou `copy ftp:` peut être utilisé pour ce fichier synthétique; suivre les prompts propres à la version et ne copier aucun fichier de configuration avec ces protocoles.

## Critères de réussite et nettoyage

**Réussite si :** PC-ADMIN peut ouvrir SSH; PC-REFUSE et Telnet ne peuvent pas ouvrir de session; `show ip ssh` confirme SSHv2; le fichier SCP apparaît avec le bon contenu et le même SHA-256; si FTP/TFTP sont testés, seul le fichier fictif est transféré depuis/vers le serveur isolé.

À la fin, désactiver FTP/TFTP, supprimer le fichier synthétique et le compte du serveur si celui-ci ne sert qu'au lab. Révoquer les secrets temporaires, puis enlever la clé/configuration de lab si l'équipement va être réutilisé. Garder la session console disponible pendant toute modification d'accès distant.

## Dépannage et remise à zéro

Vérifiez `show ip ssh`, `show version`, `dir flash:` et les destinations proposées par `copy ?`; les fonctions SSH/SCP et systèmes de fichiers diffèrent suivant l'image. Une option absente signifie que le transfert concerné n'est pas testable avec cette image. N'écrivez pas de fichier hors de la maquette. Restaurer un snapshot remet l'état initial.
