**Niveau de difficulté : Junior**

# TP — Principes Ansible : idempotence sur localhost

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Identifier inventaire, play, tâches, modules et résultat d’un playbook.
- Comprendre l’idempotence à partir d’une ressource locale non destructive.
- Distinguer simulation, contrôle et changement réseau réel.

## Prérequis
YAML de base et terminal. Ansible est facultatif; aucun équipement réseau ni accès distant n’est nécessaire.

## Matériel et données
Éditeur et, facultativement, Ansible installé localement. Utilisez `localhost` et une variable, jamais un routeur ou une cible distante.

## Étapes
1. Créez `inventaire.ini` :
   ```ini
   [lab]
   localhost ansible_connection=local
   ```
2. Créez `principes.yml` pour matérialiser un fichier de rapport dans le répertoire courant :
   ```yaml
   - name: Exercice d'idempotence local
     hosts: localhost
     connection: local
     gather_facts: false
     tasks:
       - name: Ecrire le marqueur du laboratoire
         ansible.builtin.copy:
           dest: ./etat-lab.txt
           content: "VLAN de test: 20
"
           mode: "0644"
   ```
3. Vérifiez la syntaxe : `ansible-playbook -i inventaire.ini --syntax-check principes.yml`.
4. Si Ansible est disponible, lancez `ansible-playbook -i inventaire.ini principes.yml --check --diff`, puis exécutez sans `--check` dans ce dossier de travail uniquement.
5. Relancez une fois : la deuxième exécution ne doit pas changer le contenu (état `ok` plutôt que `changed`).
6. Faites le lien réseau : une tâche qui pousserait une configuration sur un équipement exige inventaire vérifié, authentification sécurisée et revue; elle n’est pas exécutée dans ce TP.

## Validation / résultat attendu
Syntaxe YAML valide; le fichier ne contient que le marqueur attendu; seconde exécution idempotente. Sans Ansible, décrivez le résultat attendu à partir des états `check/diff`.

## Livrable
`inventaire.ini`, `principes.yml`, sortie syntax-check et courte explication d’idempotence et des limites du mode check.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Un opérateur veut comprendre l’idempotence Ansible sur un fichier local avant d’envisager toute opération réseau.
- **Topologie :** dans GNS3, créez `VPCS-A — R1 (IOSv)`. Reliez le VPCS à `G0/0` et choisissez `192.0.2.0/24` (documentation). Sur R1 :
  ```text
  configure terminal
  hostname R1
  interface GigabitEthernet0/0
   ip address 192.0.2.1 255.255.255.0
   no shutdown
  end
  ```
  Sur VPCS-A : `ip 192.0.2.10/24 192.0.2.1`. Vérifiez avant l’activité : `show ip interface brief` doit afficher G0/0 `up/up`, puis `ping 192.0.2.1` doit répondre.
- **Étapes :** Dans GNS3, créez VPCS-A–R1 IOSv et confirmez la connectivité avec `show ip interface brief` et `ping 192.0.2.10`. Gardez Ansible strictement sur `localhost` comme le playbook de la leçon : `ansible-playbook -i inventaire.ini --syntax-check principes.yml`, puis `ansible-playbook -i inventaire.ini principes.yml --check --diff` et exécution locale.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : le fichier marqueur local existe et la seconde exécution est `ok`, non `changed`; la connectivité GNS3 est indépendante. Si Ansible manque, décrivez le résultat attendu sans installation ni ciblage distant. Nettoyez `etat-lab.txt`; réinitialisez l’interface IOS seulement si vous l’avez modifiée.
