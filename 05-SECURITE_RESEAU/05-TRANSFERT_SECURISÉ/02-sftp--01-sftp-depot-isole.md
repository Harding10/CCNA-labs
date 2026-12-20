**Niveau de difficulté : Intermédiaire**

# SFTP : dépôt de fichiers par compte dédié

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un projet GNS3 isolé, R1 (IOSv) et SW1 (IOSvL2) fournissent le réseau Cisco auquel sont raccordés un client Linux et un serveur Linux OpenSSH. Les VM ne sont que les clients/serveurs de transfert de cette maquette; elles ne constituent pas une alternative locale. La mission porte sur « sftp : dépôt de fichiers par compte dédié avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Configurer un compte SFTP dédié sur une VM de laboratoire, interdire l’authentification root et vérifier accès au seul dépôt prévu.

## Prérequis

Connaître Linux et SSH; GNS3 avec un IOSv R1, un commutateur IOSvL2 SW1 et deux VM Linux jetables (client et serveur OpenSSH). Les commandes Linux sont exécutées uniquement sur les deux VM de cette maquette Cisco.

## Topologie isolée

Dans GNS3, raccordez R1 G0/0, le client Linux et le serveur OpenSSH à SW1 sur le même LAN. Attribuez R1 `192.0.2.1/24`, au client `192.0.2.10/24` et au serveur `192.0.2.20/24`; utilisez `192.0.2.1` comme passerelle des deux VM. Aucune connexion Cloud/NAT ou redirection de port vers Internet; données non sensibles de démonstration.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
! Sur R1, préparer et vérifier le LAN Cisco de la maquette
configure terminal
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
show ip interface brief
# Sur les VM Linux, adapter eth0 à l'interface raccordée dans GNS3.
# Client :
sudo ip addr replace 192.0.2.10/24 dev eth0
sudo ip link set eth0 up
sudo ip route replace default via 192.0.2.1
# Serveur :
sudo ip addr replace 192.0.2.20/24 dev eth0
sudo ip link set eth0 up
sudo ip route replace default via 192.0.2.1
ping -c 3 192.0.2.1
! Serveur Debian/Ubuntu de lab: compte dédié et répertoire chroot
sudo groupadd sftp_lab
sudo useradd -g sftp_lab -d /upload -s /usr/sbin/nologin depotlab
sudo mkdir -p /srv/sftp/depotlab/upload
sudo chown root:root /srv/sftp/depotlab
sudo chmod 755 /srv/sftp/depotlab
sudo chown depotlab:sftp_lab /srv/sftp/depotlab/upload
sudo chmod 750 /srv/sftp/depotlab/upload
! Sur le client, générer une clé jetable puis afficher uniquement sa clé publique
ssh-keygen -t ed25519 -f ~/.ssh/lab_ed25519
cat ~/.ssh/lab_ed25519.pub
printf 'fichier synthétique de démonstration\n' > ~/fichier-demo.txt
! Sur le serveur, créer /etc/ssh/authorized_keys/depotlab et y coller la ligne publique complète
sudo install -d -o root -g root -m 755 /etc/ssh/authorized_keys
sudoedit /etc/ssh/authorized_keys/depotlab
sudo chown root:root /etc/ssh/authorized_keys/depotlab
sudo chmod 644 /etc/ssh/authorized_keys/depotlab
! Dans la section globale de sshd_config, avant tout bloc Match:
Subsystem sftp internal-sftp
PermitRootLogin no
PasswordAuthentication no
AuthorizedKeysFile /etc/ssh/authorized_keys/%u
Match Group sftp_lab
    ChrootDirectory /srv/sftp/%u
    ForceCommand internal-sftp
    AllowTcpForwarding no
    X11Forwarding no
! Vérifier la configuration et recharger le service OpenSSH.
```

## Validation

```text
sudo sshd -t
sudo systemctl reload ssh
sftp -i ~/.ssh/lab_ed25519 depotlab@192.0.2.20
! Dans SFTP: pwd; put fichier-demo.txt; ls; cd .. (doit rester dans le chroot).
```

### Résultats attendus

La validation `sshd -t` réussit. Le client s’authentifie par clé et peut déposer/lire un fichier dans `upload`; le chemin parent chrooté appartient à root et n’est pas modifiable par l’utilisateur. L’accès root par SSH est désactivé sur le serveur de labo. Ne pas reprendre tel quel sans revue des distributions et politiques locales.

## Livrable

Fournir extrait de configuration sans clé privée, sorties de droits/propriétaires, résultat SFTP et preuve qu’on ne sort pas du chroot. Retirer clés/comptes/VM une fois terminé.

## Manipulation Cisco IOSv / GNS3 — vérifier la capacité, sans prétendre fournir SFTP

1. Dans un projet GNS3 isolé, démarrez un IOSv R1 et un VPCS PC-A sur `192.0.2.0/24`; reliez-les directement. Les identifiants ci-dessous sont jetables et ne doivent jamais être réutilisés.
2. Sur R1, configurez une interface de gestion et un compte de lab, puis examinez les fonctions disponibles :
   ```ios
   configure terminal
   interface g0/0
    ip address 192.0.2.1 255.255.255.0
    no shutdown
   ip domain-name lab.test
   username labadmin privilege 15 secret LabTemp-Only
   crypto key generate rsa modulus 1024
   ip ssh version 2
   line vty 0 4
    login local
    transport input ssh
   end
   show ip ssh
   copy running-config ?
   ```
3. PC-A sert uniquement à confirmer la connectivité IP (`ip 192.0.2.10/24 192.0.2.1`, puis `ping 192.0.2.1`). Il ne possède pas de client SFTP dans VPCS.

**Attendu et contrainte :** `show ip ssh` indique si SSH est activé; l'aide `copy` montre les destinations prises en charge par l'image. IOS/IOSv classique n'offre pas un serveur SFTP complet et VPCS ne fournit pas de client SFTP : un transfert SFTP réussi n'est donc pas reproductible avec ces seules images. N'inventez pas une commande IOS SFTP ni un résultat de transfert. La prise en charge SCP dépend aussi de la version et de l'image.

**Dépannage / remise :** si la génération de clé ou `ip ssh` est refusée, vérifiez les capacités cryptographiques de l'image avec `show version` et `crypto ?`. Vérifiez G0/0 avec `show ip interface brief`. Supprimez le compte de lab (`no username labadmin`) et restaurez le snapshot; ne reliez jamais ce projet à un réseau de production.

## Dépannage et remise à zéro

Vérifiez `show ip ssh`, `show version`, `dir flash:` et les destinations proposées par `copy ?`; les fonctions SSH/SCP et systèmes de fichiers diffèrent suivant l'image. Une option absente signifie que le transfert concerné n'est pas testable avec cette image. N'écrivez pas de fichier hors de la maquette. Restaurer un snapshot remet l'état initial.
