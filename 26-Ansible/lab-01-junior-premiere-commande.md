# Lab 01 — Une première commande avec Ansible

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

**Niveau : Junior**

## Objectif

Faire exécuter `show ip interface brief` sur R1 par Ansible, sans te connecter toi-même au routeur, et lire le résultat.

## Scénario professionnel

Vous êtes technicien réseau junior dans une équipe qui souhaite automatiser la collecte d'état de ses routeurs Cisco. Plutôt que d'ouvrir manuellement des sessions SSH sur chaque équipement, votre responsable vous demande d'exécuter une première vérification à distance sur R1 avec Ansible.

Votre mission consiste à :

1. Préparer l'accès SSH et le compte administrateur privilégié sur R1, puis tester la connexion.
2. Rédiger le fichier d'inventaire `inventaire.ini` et le playbook `lire-etat.yml` utilisant `cisco.ios.ios_command`.
3. Lancer le playbook et interpréter le résultat ainsi que le récapitulatif `PLAY RECAP`.
4. Exécuter une commande ponctuelle en ligne (ad-hoc) sur le groupe `routeurs` pour vérifier l'horloge.

## Topologie

La maquette commune du [README](README.md). Seul R1 est utilisé.

## Prérequis

[SSH-AAA, lab 01](../19-SSH-AAA/lab-01-junior-ssh-comptes-locaux.md) (SSH et compte `admin`) et la préparation d'Ansible décrite dans le [README](README.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range Ethernet0/0 - 2
 switchport mode access
 no shutdown
exit
interface range Ethernet0/1 - 2
 spanning-tree portfast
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
 ip address dhcp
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

Relève l'adresse de `f0/0` (`show ip interface brief`) : c'est `<IP-R1>`.

### Sur ta machine : l'inventaire

Fichier `inventaire.ini` :

```ini
[routeurs]
R1 ansible_host=<IP-R1>

[routeurs:vars]
ansible_connection=ansible.netcommon.network_cli
ansible_network_os=cisco.ios.ios
ansible_user=admin
ansible_password=Lab-Admin-2026
ansible_host_key_checking=False
```

Fichier `lire-etat.yml` :

```yaml
---
- name: Lire l'état de R1
  hosts: routeurs
  gather_facts: false
  tasks:
    - name: Interfaces
      cisco.ios.ios_command:
        commands:
          - show ip interface brief
      register: sortie

    - name: Afficher le résultat
      ansible.builtin.debug:
        var: sortie.stdout_lines
```

Le mot de passe en clair dans l'inventaire n'est acceptable que pour un laboratoire. En production, on le place dans un coffre chiffré (`ansible-vault`).

## Vérification

1. Test de connexion : `ssh admin@<IP-R1>`. Si R1 répond, ferme-le (`exit`).
2. Lance le playbook :

```text
ansible-playbook -i inventaire.ini lire-etat.yml
```

3. Lis le résultat : la ligne `PLAY RECAP` indique `R1 : ok=2 changed=0 unreachable=0 failed=0`. La sortie de la commande est affichée ligne par ligne dans la tâche `Afficher le résultat`.
4. Change la commande dans le fichier (par exemple `show version | include uptime`) et relance.
5. Même chose en une seule ligne, sans playbook :

```text
ansible routeurs -i inventaire.ini -m cisco.ios.ios_command -a "commands='show clock'"
```

## Lire un playbook

| Élément | Rôle |
|---|---|
| `hosts: routeurs` | Les équipements visés, définis dans l'inventaire |
| `gather_facts: false` | Pas de collecte automatique (conçue pour des serveurs Linux) |
| `cisco.ios.ios_command` | Module : exécute des commandes `show` |
| `register: sortie` | Garde le résultat dans une variable |
| `debug` | Affiche la variable |

## À retenir

Un playbook décrit **ce qu'on veut**, dans un fichier relisable et rejouable. La même ligne peut viser 1 ou 100 routeurs : il suffit de les lister dans l'inventaire.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `unreachable` / timeout | `ping <IP-R1>` depuis ta machine, puis `ssh admin@<IP-R1>`. |
| `no matching key exchange method` | Le SSH de R1 est ancien : ajoute `ansible_ssh_common_args='-o KexAlgorithms=+diffie-hellman-group14-sha1 -o HostKeyAlgorithms=+ssh-rsa'` dans les variables de l'inventaire, ou active `ip ssh server algorithm ...` sur R1. |
| `Authentication failed` | Utilisateur et mot de passe de l'inventaire ; le compte est-il `privilege 15` ? |
| `ansible-playbook` est introuvable | Relance `source ~/ansible-ccna/bin/activate`. |

**Suite : [lab 02](lab-02-intermediaire-configurer-idempotence.md).**
