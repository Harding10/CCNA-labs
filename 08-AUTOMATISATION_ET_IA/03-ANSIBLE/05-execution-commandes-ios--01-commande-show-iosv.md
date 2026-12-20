**Niveau de difficulté : Intermédiaire**

# TP — Exécuter une commande de vérification IOS avec Ansible

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectif

Depuis un contrôleur Ansible placé dans la maquette GNS3, exécuter une commande
IOS en lecture seule, collecter sa sortie et vérifier l’état d’une interface.
Ce lab complète les exercices de simulation locale : il ne configure pas le
routeur.

## Prérequis

- Connaître les commandes IOS de base et l’adressage IPv4.
- GNS3 avec un routeur IOSv et une VM Linux de laboratoire pouvant servir de
  contrôleur Ansible.
- Ansible ainsi que les collections `ansible.netcommon` et `cisco.ios`
  installés sur la VM avant l’exercice.
- Un projet GNS3 isolé, sans Cloud, NAT, bridge ou connexion vers un réseau réel.

Les images Cisco doivent être obtenues et utilisées conformément à leurs
conditions de licence. N’utilisez qu’un mot de passe temporaire propre au lab.

## Topologie et adressage

Reliez directement le contrôleur Linux à `R1 IOSv G0/0` dans GNS3 :

```text
Contrôleur Ansible Linux 192.0.2.10/24 ─── R1 IOSv G0/0 192.0.2.1/24
```

Le contrôleur Linux est uniquement la machine qui lance Ansible dans cette
topologie GNS3; il ne remplace pas IOS ni le lab Cisco.

## Étape 1 — Préparer l’accès SSH sur R1

À la console GNS3 de R1, configurez l’adresse et un accès SSH temporaire :

```text
enable
configure terminal
hostname R1
ip domain-name lab.local
username ansible privilege 15 secret MOT_DE_PASSE_TEMPORAIRE
crypto key generate rsa modulus 2048
ip ssh version 2
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
line vty 0 4
 login local
 transport input ssh
end
```

Sur la VM Linux, configurez `192.0.2.10/24` sur l’interface GNS3 reliée à R1.
Vérifiez depuis cette VM que `192.0.2.1` est joignable, puis connectez-vous
une première fois en SSH pour accepter la clé d’hôte du routeur de labo.

## Étape 2 — Déclarer l’équipement

Créez un fichier `inventory.yml` :

```yaml
all:
  children:
    ios_lab:
      hosts:
        R1:
          ansible_host: 192.0.2.1
          ansible_user: ansible
          ansible_connection: ansible.netcommon.network_cli
          ansible_network_os: cisco.ios.ios
```

Le playbook demandera le mot de passe à l’exécution; ne l’écrivez pas dans
l’inventaire, le playbook ou un dépôt Git.

## Étape 3 — Exécuter uniquement une commande `show`

Créez `verifier.yml` :

```yaml
---
- name: Vérifier l’interface de R1 dans le lab
  hosts: ios_lab
  gather_facts: false
  tasks:
    - name: Lire l’état des interfaces
      cisco.ios.ios_command:
        commands:
          - show ip interface brief
      register: resultat

    - name: Afficher la sortie IOS collectée
      ansible.builtin.debug:
        var: resultat.stdout_lines
```

Depuis le contrôleur, lancez :

```bash
ansible-playbook -i inventory.yml verifier.yml --ask-pass
```

La tâche ne contient qu’une commande de lecture `show`. N’ajoutez pas de tâche
`configure`, de commande de changement ou de mécanisme de sauvegarde.

## Vérification

- La sortie Ansible contient `GigabitEthernet0/0` avec l’adresse
  `192.0.2.1` et un état `up/up`.
- Comparez cette sortie à `show ip interface brief` saisi à la console IOS.
- Si la connexion échoue, vérifiez l’adressage du contrôleur, la portée SSH, le
  compte local et les collections; ne désactivez pas la sécurité SSH.
- Aucune configuration IOS ne doit changer pendant le playbook.

## À rendre

Fournir l’inventaire expurgé, le playbook, la sortie Ansible sans secret et une
comparaison avec la sortie console. Supprimez le compte de lab et les clés SSH
temporaires si la maquette est conservée pour un autre exercice; sinon,
restaurez le snapshot GNS3.

## Limites

La disponibilité de SSH et de `cisco.ios.ios_command` dépend de l’image IOSv,
des versions Ansible et des collections installées. Si l’image ne prend pas
ces fonctions en charge, utilisez une image de laboratoire compatible; ne
présentez pas l’exercice de parsing local de sortie fictive comme une exécution
Ansible contre IOS.
