# Lab 03 — Plusieurs routeurs, variables et sauvegardes

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

**Niveau : Avancé**

## Objectif

Gérer deux routeurs avec un seul playbook : une adresse différente pour chacun grâce aux variables, puis sauvegarde automatique de leurs configurations dans des fichiers.

## Scénario professionnel

Vous êtes ingénieur automatisation réseau chargé d'homogénéiser l'administration des routeurs R1 et R2 depuis un poste de contrôle unique. L'équipe d'exploitation réclame un playbook réutilisable, capable d'attribuer des adresses spécifiques à chaque routeur et d'archiver systématiquement leurs configurations.

Votre mission consiste à :

1. Construire l'inventaire et les fichiers `host_vars/R1.yml` et `host_vars/R2.yml` définissant `loopback_ip`.
2. Rédiger `deployer.yml` pour configurer `Loopback10` et sauvegarder chaque routeur dans `./sauvegardes/`.
3. Prévisualiser, appliquer le playbook et comparer les fichiers de sauvegarde générés.
4. Tester l'exécution ciblée avec `--limit R2` et repérer une dérive de configuration via `--check --diff`.

## Topologie

La maquette commune du [README](README.md) : R1 et R2 sur SW1, relié au nœud NAT.

## Prérequis

[Lab 01](lab-01-junior-premiere-commande.md) et [lab 02](lab-02-intermediaire-configurer-idempotence.md).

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

### R1 et R2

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

Sur R2, remplace `hostname R1` par `hostname R2`. Relève les adresses reçues : `<IP-R1>` et `<IP-R2>`.

### Sur ta machine : les fichiers

Arborescence à créer :

```text
lab03/
├── inventaire.ini
├── deployer.yml
└── host_vars/
    ├── R1.yml
    └── R2.yml
```

`inventaire.ini` :

```ini
[routeurs]
R1 ansible_host=<IP-R1>
R2 ansible_host=<IP-R2>

[routeurs:vars]
ansible_connection=ansible.netcommon.network_cli
ansible_network_os=cisco.ios.ios
ansible_user=admin
ansible_password=Lab-Admin-2026
ansible_host_key_checking=False
```

`host_vars/R1.yml` :

```yaml
---
loopback_ip: 10.10.10.1
```

`host_vars/R2.yml` :

```yaml
---
loopback_ip: 10.10.10.2
```

`deployer.yml` :

```yaml
---
- name: Déployer la configuration de gestion
  hosts: routeurs
  gather_facts: false
  tasks:
    - name: Loopback de gestion
      cisco.ios.ios_config:
        parents: interface Loopback10
        lines:
          - description GERE-PAR-ANSIBLE
          - "ip address {{ loopback_ip }} 255.255.255.255"

    - name: Sauvegarder la configuration
      cisco.ios.ios_config:
        backup: true
        backup_options:
          dir_path: ./sauvegardes
          filename: "{{ inventory_hostname }}.cfg"
```

Les fichiers de `host_vars/` portent le **nom de l'équipement** : Ansible les charge automatiquement, et la variable `{{ loopback_ip }}` prend la valeur propre à chaque routeur.

## Vérification

1. Liste ce qu'Ansible a compris de l'inventaire :

```text
ansible-inventory -i inventaire.ini --list
```

   Chaque routeur apparaît avec ses variables, dont `loopback_ip`.

2. Prévisualise : `ansible-playbook -i inventaire.ini deployer.yml --check --diff`. Les deux routeurs recevront chacun **leur** adresse.
3. Applique : `ansible-playbook -i inventaire.ini deployer.yml`. `PLAY RECAP` : une ligne par routeur, `changed` pour la première tâche.
4. Sur R1 : `show ip interface brief | include Loopback10` : `10.10.10.1`. Sur R2 : `10.10.10.2`.
5. Dans ton dossier : `sauvegardes/R1.cfg` et `sauvegardes/R2.cfg` existent. Compare-les : `diff sauvegardes/R1.cfg sauvegardes/R2.cfg`. Les différences sont le nom d'hôte, l'adresse de `f0/0` et la loopback.
6. Relance : la tâche de la loopback est `ok` (idempotence), la sauvegarde recrée les fichiers.
7. Viser un seul routeur : `ansible-playbook -i inventaire.ini deployer.yml --limit R2`.

### Détecter une dérive

Sur R2, change à la main l'adresse de `Loopback10` (par exemple `10.10.10.99`). Lance `ansible-playbook -i inventaire.ini deployer.yml --check --diff` : Ansible signale que R2 a divergé et montre la correction qu'il apporterait. R1 reste conforme.

## À retenir

- L'inventaire dit **qui**, le playbook dit **quoi**, les variables disent **ce qui change d'un équipement à l'autre**.
- Une sauvegarde automatique et datée de toutes les configurations est l'un des premiers usages d'Ansible en entreprise.
- Pour aller plus loin : placer ces fichiers dans un dépôt Git donne l'historique de chaque changement du réseau.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Un seul routeur répond | Son adresse dans l'inventaire, `ping`, `ssh admin@<IP>`. |
| `loopback_ip` indéfinie | Le fichier de `host_vars/` porte-t-il exactement le nom de l'équipement (`R1.yml`) ? |
| Pas de dossier `sauvegardes/` | Lance le playbook depuis le dossier `lab03/`. |
