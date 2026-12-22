# Lab 01 — Sauvegarder une configuration avec SCP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SFTP-SCP-7C3AED?style=for-the-badge" alt="Domaine sftp-scp">
</div>

**Niveau : Intermédiaire**

## Objectif

Envoyer la configuration de R1 vers R2 par SCP, un transfert chiffré qui s'appuie sur SSH, puis la retrouver sur R2.

## Scénario professionnel

Vous êtes technicien réseau dans une entreprise où les sauvegardes de configuration doivent transiter de manière chiffrée afin de protéger les mots de passe hachés, les ACL et la topologie interne.

Avant d'industrialiser la sauvegarde sur un serveur dédié, vous devez qualifier le transfert bidirectionnel SCP entre le routeur R1 (`192.0.2.1/24`) et le routeur serveur R2 (`192.0.2.2/24`) reliés par SW1.

Votre mission consiste à :

1. Préparer la connectivité IP sur SW1, R1 et R2, puis activer SSHv2, AAA local et le serveur SCP sur R2.
2. Sauvegarder la configuration active de R1 dans la flash de R2 via `copy running-config scp://...`.
3. Vérifier la présence et le contenu du fichier sur R2 ainsi que l'ouverture de la session SSH durant le transfert.
4. Tester la restauration inverse du fichier de R2 vers la flash de R1.

## Topologie

La maquette commune du [README](README.md).

```text
R1 ──(f0/0)── SW1 ──(e0/1)── R2
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 (source) | f0/0 | `192.0.2.1/24` |
| R2 (serveur SCP) | f0/0 | `192.0.2.2/24` |

## Prérequis

[SSH-AAA, lab 03](../19-SSH-AAA/lab-03-intermediaire-aaa-local.md) : le serveur SCP de R2 s'appuie sur SSH et sur AAA.

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range Ethernet0/0 - 1
 switchport mode access
 no shutdown
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
ip domain-name lab.test
interface FastEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
write memory
```

### R2 (serveur SCP)

```text
enable
configure terminal
hostname R2
ip domain-name lab.test
interface FastEthernet0/0
 ip address 192.0.2.2 255.255.255.0
 no shutdown
exit
username admin privilege 15 secret Lab-Admin-2026
crypto key generate rsa modulus 2048
ip ssh version 2
aaa new-model
aaa authentication login default local
aaa authorization exec default local
ip scp server enable
line vty 0 4
 login authentication default
 authorization exec default
 transport input ssh
end
write memory
```

Le serveur SCP d'IOS exige SSH, AAA et un compte de niveau 15. Ouvre une console de R2 avant de tester.

## Vérification

1. Sur R1 : `ping 192.0.2.2` répond.
2. Sur R2 : `show ip ssh` : SSH activé ; `show running-config | include scp` : `ip scp server enable`.
3. Sur R1, envoie la configuration à R2 :

```text
copy running-config scp://admin@192.0.2.2/flash:R1-sauvegarde.cfg
```

   R1 demande l'adresse du serveur (appuie sur Entrée), le nom du fichier (Entrée), puis le mot de passe `Lab-Admin-2026`. Le transfert affiche `!!` puis `bytes copied`.

4. Sur R2 : `dir flash:` : le fichier `R1-sauvegarde.cfg` est présent.
5. Sur R2 : `more flash:R1-sauvegarde.cfg`. Tu lis la configuration de R1, en clair dans le fichier (mais transportée chiffrée).
6. Sur R2 : une session SSH doit apparaître pendant le transfert : `show ssh`.

### Dans l'autre sens

Sur R1 :

```text
copy scp://admin@192.0.2.2/flash:R1-sauvegarde.cfg flash:R1-restauree.cfg
```

`dir flash:` sur R1 contient maintenant `R1-restauree.cfg`.

## À retenir

- SCP transporte le fichier dans une session SSH : mot de passe et contenu sont chiffrés.
- Sur un serveur IOS, le chemin se termine par le système de fichiers (`flash:`) puis le nom.
- Pour automatiser une sauvegarde régulière, on se sert d'un serveur central (Linux) qui interroge les équipements en SSH ; voir le dossier Ansible.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `Authentication failed` | Compte `admin` (niveau 15) sur R2 ? `aaa authorization exec default local` ? |
| `Connection refused` | `ip scp server enable` est-il présent ? SSH fonctionne-t-il depuis R1 (`ssh -l admin 192.0.2.2`) ? |
| `%Error opening ... (No such file or directory)` | Le chemin de destination : `flash:` doit précéder le nom du fichier. |

**Suite : [lab 02](lab-02-intermediaire-integrite-md5.md).**
