# Lab 02 — Configurer avec Ansible et comprendre l'idempotence

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

**Niveau : Intermédiaire**

## Objectif

Modifier la configuration de R1 avec Ansible, prévisualiser le changement avant de l'appliquer, puis constater qu'un second lancement ne change plus rien : c'est l'**idempotence**.

## Scénario professionnel

Vous êtes administrateur réseau et devez standardiser une interface de gestion (`Loopback10`) ainsi que la localisation SNMP sur le routeur R1. La direction exige que tout changement soit prévisualisé avant déploiement et qu'une exécution répétée ne perturbe jamais un équipement déjà conforme.

Votre mission consiste à :

1. Écrire le playbook `configurer.yml` avec le module `cisco.ios.ios_config` et la sauvegarde conditionnelle (`save_when: modified`).
2. Prévisualiser les modifications sans les appliquer grâce aux options `--check --diff`.
3. Déployer le playbook puis le relancer immédiatement pour vérifier le comportement idempotent (`changed=0`).
4. Simuler une modification manuelle sur `Loopback10` et constater comment Ansible corrige la dérive.

## Topologie

Celle du [lab 01](lab-01-junior-premiere-commande.md) : R1, SW1, nœud NAT, ta machine.

## Prérequis

[Lab 01](lab-01-junior-premiere-commande.md) : R1, SW1 et l'inventaire `inventaire.ini` sont prêts.

## Configuration

### Sur ta machine : `configurer.yml`

```yaml
---
- name: Configurer R1
  hosts: routeurs
  gather_facts: false
  tasks:
    - name: Créer une loopback de gestion
      cisco.ios.ios_config:
        parents: interface Loopback10
        lines:
          - description GERE-PAR-ANSIBLE
          - ip address 10.10.10.1 255.255.255.255

    - name: Définir l'emplacement SNMP
      cisco.ios.ios_config:
        lines:
          - snmp-server location Laboratoire-GNS3

    - name: Enregistrer si la configuration a changé
      cisco.ios.ios_config:
        save_when: modified
```

## Vérification

1. **Simulation** (rien n'est modifié) :

```text
ansible-playbook -i inventaire.ini configurer.yml --check --diff
```

   Ansible montre ce qu'il **ajouterait** : les lignes de la loopback et de `snmp-server location`. `PLAY RECAP` : `changed=2` ou plus.

2. **Application** :

```text
ansible-playbook -i inventaire.ini configurer.yml
```

   Les tâches sont en `changed`. Sur R1 : `show running-config interface Loopback10` : la description et l'adresse sont là. `show running-config | include snmp-server location` : l'emplacement aussi.

3. **Idempotence.** Relance la même commande :

```text
ansible-playbook -i inventaire.ini configurer.yml
```

   Cette fois, `PLAY RECAP` : `changed=0`. Ansible a comparé l'état voulu à l'état réel, les a trouvés identiques, et n'a rien envoyé.

4. **Dérive.** Sur R1, modifie à la main : `interface Loopback10` puis `description MODIFIE-A-LA-MAIN`. Relance le playbook : la tâche repasse en `changed`, et la description revient à `GERE-PAR-ANSIBLE`. Ansible a **corrigé** l'écart.

5. Vérifie : `show running-config interface Loopback10`.

## Comparaison avec les commandes à la main

| | À la main (SSH) | Ansible |
|---|---|---|
| Rejouer sur 50 routeurs | 50 sessions | Une commande |
| Relancer deux fois | Peut dupliquer ou casser | Sans effet si déjà conforme |
| Voir avant d'appliquer | Non | `--check --diff` |
| Trace de ce qui a été fait | Mémoire de l'administrateur | Le fichier lui-même |

## À retenir

- Un playbook décrit un **état voulu**, pas une suite d'actions : l'appliquer deux fois donne le même résultat.
- `--check --diff` permet de relire un changement avant de le déployer.
- C'est le principe de l'**infrastructure décrite par du code** : le fichier est la source de vérité, pas la mémoire de l'équipement.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `changed` à chaque lancement | La ligne diffère de ce que R1 affiche : compare avec `show running-config`. Un espace de trop suffit. |
| `failed` sur `parents` | L'interface s'écrit-elle exactement `interface Loopback10` ? |
| `save_when` échoue | R1 accepte-t-il `copy running-config startup-config` ? |

**Suite : [lab 03](lab-03-avance-plusieurs-routeurs-sauvegardes.md).**
