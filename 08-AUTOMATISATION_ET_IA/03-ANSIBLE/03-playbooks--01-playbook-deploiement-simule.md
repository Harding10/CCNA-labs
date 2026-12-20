**Niveau de difficulté : Intermédiaire**

# TP — Playbooks : rendre un déploiement réseau lisible et vérifiable

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Écrire un playbook avec variables, précontrôles et tâches déclaratives.
- Comprendre les modes check/diff et les limites d’une simulation.
- Revoir le changement avant toute application réseau.

## Prérequis
Bases YAML, VLAN et Ansible. Aucune connexion à un équipement n’est autorisée ni nécessaire.

## Matériel et données
Éditeur, Ansible facultatif, `localhost`. Scénario : le VLAN 20 doit être décrit `USERS-LAB` sur papier seulement.

## Étapes
1. Créez `plan.yml` avec ce playbook local sans effets réseau :
   ```yaml
   - name: Préparer un changement fictif
     hosts: localhost
     connection: local
     gather_facts: false
     vars:
       vlan_id: 20
       vlan_name: USERS-LAB
     tasks:
       - name: Vérifier une plage de VLAN de laboratoire
         ansible.builtin.assert:
           that:
             - vlan_id | int >= 1
             - vlan_id | int <= 4094
           fail_msg: "VLAN hors plage"
       - name: Afficher le changement proposé
         ansible.builtin.debug:
           msg: "Proposition: VLAN {{ vlan_id }} nommé {{ vlan_name }} (aucune configuration appliquée)"
   ```
2. Vérifiez la syntaxe avec `ansible-playbook -i localhost, -c local --syntax-check plan.yml` si disponible.
3. Exécutez localement le playbook et notez que `debug` n’applique aucune configuration à un équipement.
4. Changez `vlan_id` en `5000` et relancez : l’assertion doit échouer avant le message de proposition.
5. Expliquez pourquoi `--check` ne garantit pas la sûreté de tous les modules et pourquoi le diff doit être relu.

## Validation / résultat attendu
Avec VLAN 20, assertion réussie et message clair; avec 5000, arrêt contrôlé. Aucune tâche `ios_config`, connexion SSH ou changement réel n’est inclus.

## Livrable
`plan.yml`, sorties des deux cas, checklist de revue et explication des modes de simulation.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Le VLAN 20 doit être décrit USERS-LAB sur papier, puis contrôlé par assertion avant qu’un opérateur envisage une action.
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
- **Étapes :** Dans GNS3, placez IOSvL2 SW1 et R1 IOSv; vérifiez depuis la console de SW1 `show vlan brief` et `show interfaces status`, sans pousser le playbook sur l’équipement. Exécutez localement le playbook existant : `ansible-playbook -i localhost, -c local --syntax-check plan.yml`, puis `ansible-playbook -i localhost, -c local plan.yml`; passez VLAN à 5000 et rejouez.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : VLAN 20 passe l’assertion et affiche une proposition; 5000 échoue avant le message. Aucun module IOS ni changement de configuration n’est présent. Si la syntaxe échoue, vérifiez l’indentation YAML; rétablissez vlan_id à 20.
