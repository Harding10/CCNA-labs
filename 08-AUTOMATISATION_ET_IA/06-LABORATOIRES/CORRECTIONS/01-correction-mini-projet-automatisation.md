**Niveau de difficulté : Intermédiaire**

# TP — Correction : mini-projet d’automatisation réseau contrôlée

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Comparer une solution à un état réseau souhaité sans toucher aux équipements.
- Vérifier l’idempotence, les préconditions et la gestion du changement.
- Argumenter pourquoi un diff ne vaut pas autorisation d’exécution.

## Prérequis
Avoir lu l’énoncé « mini-projet d’automatisation contrôlée »; bases JSON et VLAN.

## Matériel et données
Python 3 standard facultatif. Jeu fictif : VLAN 20 est attendu sur `Gi0/1`
de SW1, SW2 et SW3; l’état observé est VLAN 20 sur SW1/SW3 et VLAN 10 sur
SW2. VLAN 20 existe sur les trois équipements.

## Étapes
1. Encodez l’état souhaité et l’état observé dans le même schéma JSON :
   ```python
   import json

   souhaite = json.loads("""{
     "SW1": {"vlans": [10, 20], "ports": {"Gi0/1": 20}},
     "SW2": {"vlans": [10, 20], "ports": {"Gi0/1": 20}},
     "SW3": {"vlans": [10, 20], "ports": {"Gi0/1": 20}}
   }""")
   observe = json.loads("""{
     "SW1": {"vlans": [10, 20], "ports": {"Gi0/1": 20}},
     "SW2": {"vlans": [10, 20], "ports": {"Gi0/1": 10}},
     "SW3": {"vlans": [10, 20], "ports": {"Gi0/1": 20}}
   }""")

   for switch, attendu in souhaite.items():
       actuel = observe.get(switch)
       if actuel is None:
           print(f"ERREUR équipement absent: {switch}")
       elif 20 not in actuel["vlans"]:
           print(f"ERREUR VLAN 20 absent: {switch}")
       elif actuel["ports"].get("Gi0/1") != attendu["ports"]["Gi0/1"]:
           print(
               f"DIFF {switch} Gi0/1: VLAN "
               f"{actuel['ports'].get('Gi0/1')} -> "
               f"{attendu['ports']['Gi0/1']}"
           )
   ```
2. Résultat attendu : `DIFF SW2 Gi0/1: VLAN 10 -> 20`. SW1 et SW3 ne
   produisent aucune ligne.
3. Si l’équipement est absent ou VLAN 20 n’existe pas, le contrôle signale une
   erreur et ne propose pas de changement.
4. Remplacez l’état observé de SW2 par VLAN 20 et relancez : aucune ligne
   `DIFF` ne doit s’afficher. C’est le contrôle idempotent attendu.
5. Présentez l’objet, le port, le VLAN d’origine, le VLAN cible et l’impact;
   ne créez pas de connexion ni de commande de déploiement.

## Validation / résultat attendu
Un seul écart dans le cas initial, zéro écart une fois conforme, erreur bloquante si VLAN absent. L’exercice n’ouvre aucune connexion réseau.

## Livrable
Sortie de comparaison des deux états, contrôle de précondition et fiche de changement avec validation/retour arrière.

## Atelier pratique GNS3 — Alimenter le contrôle avec un état de lab

Créez trois IOSvL2 isolés nommés SW1, SW2 et SW3. Sur chacun, créez VLAN 10
et VLAN 20. Configurez `Gi0/1` en access VLAN 20 sur SW1 et SW3, mais en
access VLAN 10 sur SW2. Aucun lien vers un réseau extérieur ni aucune connexion
automatisée n’est nécessaire.

Sur chaque switch, relevez `show vlan brief` et reportez manuellement dans
l’objet JSON local les VLAN disponibles et l’affectation de `Gi0/1`. Le script
compare uniquement ces données locales. Il doit signaler SW2 comme seul écart;
après correction manuelle de SW2 vers VLAN 20 et nouvelle collecte, le rapport
ne doit plus contenir de `DIFF`. La topologie GNS3 n’est pas pilotée par le
script.
