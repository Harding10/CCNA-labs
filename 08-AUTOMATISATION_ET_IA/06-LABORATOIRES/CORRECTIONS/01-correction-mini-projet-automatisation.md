**Niveau de difficulté : Intermédiaire**

# TP — Correction : mini-projet d’automatisation réseau contrôlée

## Objectifs
- Comparer une solution à un état réseau souhaité sans toucher aux équipements.
- Vérifier l’idempotence, les préconditions et la gestion du changement.
- Argumenter pourquoi un diff ne vaut pas autorisation d’exécution.

## Prérequis
Avoir lu l’énoncé « mini-projet d’automatisation contrôlée »; bases JSON et VLAN.

## Matériel et données
Python 3 standard facultatif. Jeu fictif : état souhaité VLAN 20 sur `Gi0/1` de SW1/SW2/SW3; état observé : SW1=20, SW2=10, SW3=20; VLAN 20 déclaré sur les trois.

## Étapes
1. Encodez les états dans deux dictionnaires locaux; ne saisissez aucun secret ni adresse réelle.
2. Utilisez une comparaison déterministe :
   ```python
   souhaite = {"SW1": 20, "SW2": 20, "SW3": 20}
   observe = {"SW1": 20, "SW2": 10, "SW3": 20}
   for switch, vlan in souhaite.items():
       if switch not in observe:
           print("ERREUR équipement absent:", switch)
       elif observe[switch] != vlan:
           print(f"DIFF {switch} Gi0/1: VLAN {observe[switch]} -> {vlan}")
   ```
3. Résultat attendu : `DIFF SW2 Gi0/1: VLAN 10 -> 20`. SW1 et SW3 ne produisent aucune ligne.
4. Ajoutez un contrôle préalable que la liste des VLAN connus pour chaque équipement contient 20; sinon, arrêtez la comparaison avec une erreur plutôt que proposer le changement.
5. Remplacez l’état observé de SW2 par 20 et relancez : aucune ligne `DIFF` ne doit s’afficher. Cette propriété illustre l’idempotence du contrôle.
6. Présentez à l’opérateur l’objet, port, VLAN d’origine, VLAN cible et impact; ne construisez pas de connexion ou de commande de déploiement. La mise en production nécessiterait validation topologique, fenêtre de changement, sauvegarde et retour arrière.

## Validation / résultat attendu
Un seul écart dans le cas initial, zéro écart une fois conforme, erreur bloquante si VLAN absent. L’exercice n’ouvre aucune connexion réseau.

## Livrable
Sortie de comparaison des deux états, contrôle de précondition et fiche de changement avec validation/retour arrière.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** La correction du mini-projet est validée contre un état observable de switches GNS3, sans utiliser le script pour pousser une configuration.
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
- **Étapes :** Dans GNS3, configurez SW1 et SW2 IOSvL2 manuellement selon les états de correction; relevez `show vlan brief` et `show running-config | section vlan`. Comparez les valeurs au JSON local et exécutez seulement les tests/assertions prévus par les fichiers fournis.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : tests JSON/hôte/VLAN valides, seul l’écart SW2 apparaît au premier contrôle puis disparaît après correction manuelle. Si une commande IOS n’est pas supportée, notez-le et vérifiez l’état depuis la console; effacez uniquement les changements faits au lab.
