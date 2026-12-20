# Ansible — 3 labs

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-INDEX-7C3AED?style=for-the-badge" alt="Type index">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

Ansible pilote des dizaines d'équipements depuis un seul fichier, au lieu de se connecter à chacun. Ces labs t'amènent de la première commande lancée à distance jusqu'à la sauvegarde de plusieurs routeurs.

## Ordre conseillé

| Lab | Niveau | Ce que tu fais |
|---|---|---|
| [01 — Une première commande avec Ansible](lab-01-junior-premiere-commande.md) | Junior | Inventaire, `ios_command`, lire la sortie de R1 |
| [02 — Configurer avec Ansible](lab-02-intermediaire-configurer-idempotence.md) | Intermédiaire | `ios_config`, simulation, idempotence |
| [03 — Plusieurs routeurs et sauvegardes](lab-03-avance-plusieurs-routeurs-sauvegardes.md) | Avancé | Groupes, variables, sauvegarde automatique |

## Principe

Ansible tourne sur **ta machine** (le « contrôleur ») et se connecte en SSH aux routeurs, qui n'ont rien à installer. On décrit ce qu'on veut dans un fichier **playbook** (YAML) et un fichier **inventaire** (la liste des équipements).

## Préparer ta machine (une fois)

À faire **avant** d'isoler la maquette, car il faut Internet :

```text
sudo apt install python3-venv python3-pip
python3 -m venv ~/ansible-ccna
source ~/ansible-ccna/bin/activate
pip install ansible paramiko
ansible-galaxy collection install cisco.ios ansible.netcommon
```

À chaque nouvelle session de terminal : `source ~/ansible-ccna/bin/activate`.

## Maquette commune

```text
R1 (Gi0/0) ─┐
R2 (Gi0/0) ─┴─ SW1 ──── Nœud NAT de GNS3 ──── ta machine (Ansible)
```

Détail : `SW1 Gi0/0` vers le nœud NAT, `SW1 Gi0/1` vers `R1 Gi0/0`, `SW1 Gi0/2` vers `R2 Gi0/0`. Le nœud NAT distribue des adresses en `192.168.122.x/24`. Les labs 01 et 02 n'utilisent que R1.

Relève l'adresse de chaque routeur : `show ip interface brief`. Elle sera notée `<IP-R1>` et `<IP-R2>`.

## Plateforme

GNS3 : IOSv (avec SSH), nœud NAT, et Ansible sur ta machine.

## Les fichiers du lab

Crée un dossier de travail, par exemple `~/ansible-ccna/`, avec les fichiers donnés dans chaque lab.

## Recommencer un lab

Arrête les nœuds sans sauvegarder, ou sur chaque routeur : `erase startup-config` puis `reload`.
