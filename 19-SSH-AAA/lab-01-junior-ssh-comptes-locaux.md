# Lab 01 — SSH et comptes locaux

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SSH-AAA-7C3AED?style=for-the-badge" alt="Domaine ssh-aaa">
</div>

**Niveau : Junior**

## Objectif

Remplacer Telnet (qui envoie les mots de passe en clair) par SSH : générer des clés, créer un compte nommé, n'autoriser que SSH sur les lignes VTY, et se connecter depuis R2.

## Scénario professionnel

Vous êtes technicien réseau dans une entreprise où l'administration du routeur R1 (`192.0.2.1/24`) repose encore sur Telnet, exposant les identifiants en clair sur le réseau local.

Avant d'ouvrir l'accès à d'autres équipements, vous devez migrer l'administration à distance de R1 vers SSH version 2 avec un compte nominatif local dans le domaine `lab.test`, depuis le poste d'administration R2 (`192.0.2.2/24`).

Votre mission consiste à :

1. Configurer le nom d'hôte, le nom de domaine et le compte local privilégié `admin` sur R1.
2. Générer la paire de clés RSA 2048 bits et activer SSH version 2.
3. Restreindre les lignes VTY de R1 au seul protocole SSH avec authentification locale.
4. Valider la connexion SSH depuis R2, vérifier les sessions actives et confirmer le refus de Telnet.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[CDP-LLDP, lab 03](../12-CDP-LLDP/lab-03-intermediaire-explorer-reseau-cdp.md) (accès Telnet).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range Ethernet0/0 - 2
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
exit
username admin privilege 15 secret Lab-Admin-2026
crypto key generate rsa modulus 2048
ip ssh version 2
line vty 0 4
 login local
 transport input ssh
end
write memory
```

Le nom d'hôte et le nom de domaine sont **obligatoires** avant de générer les clés : IOS en forme le nom de la clé (`R1.lab.test`). `login local` utilise les comptes `username` ; `transport input ssh` refuse Telnet.

### R2 et R3

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 ip address 192.0.2.2 255.255.255.0
 no shutdown
end
write memory
```

(Pour R3, `hostname R3` et `192.0.2.3`.)

## Vérification

1. Sur R1 : `show ip ssh`. `SSH Enabled - version 2.0`.
2. Sur R2 : `ssh -l admin 192.0.2.1`. Le mot de passe est demandé (`Lab-Admin-2026`), puis tu arrives sur `R1#` directement en mode privilégié, grâce à `privilege 15`.
3. Sur R1 : `show ssh`. Une session entrante, version 2.0, utilisateur `admin`, avec les algorithmes de chiffrement négociés.
4. Sur R1 : `show users`. La ligne `vty` avec `admin` et l'adresse de R2.
5. Sur R2, avec `exit`, puis : `telnet 192.0.2.1` : **échec**, `Connection refused by remote host`.
6. Sur R2 : `ssh -l admin 192.0.2.1` avec un mauvais mot de passe : refusé après les essais.

## À retenir

| Étape | Pourquoi |
|---|---|
| `hostname` et `ip domain-name` | IOS en a besoin pour nommer la clé |
| `crypto key generate rsa modulus 2048` | Crée la clé de chiffrement (au moins 768 bits pour la v2, 2048 recommandé) |
| `username ... secret` | Compte nommé, mot de passe haché |
| `login local` | Vérifie les comptes de la base locale |
| `transport input ssh` | Interdit Telnet |

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `crypto key generate` est refusé | Le nom d'hôte et le domaine sont-ils définis ? |
| `ssh` : `Connection refused` | `transport input ssh` et les clés (`show crypto key mypubkey rsa`). |
| Mot de passe refusé | `show running-config | include username` : le compte existe-t-il ? |
| `ssh -l` est inconnu sur R2 | Ton image ne contient pas de client SSH. |

**Suite : [lab 02](lab-02-intermediaire-durcir-acces.md).**
