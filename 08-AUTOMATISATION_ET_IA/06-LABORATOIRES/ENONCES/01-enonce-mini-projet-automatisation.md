**Niveau de difficulté : Intermédiaire**

# TP — Énoncé : mini-projet d’automatisation réseau contrôlée

## Objectifs
- Traduire un besoin réseau en état souhaité, contrôles et tests.
- Concevoir une automatisation déclarative qui détecte un écart sans contacter d’équipement.
- Inclure sécurité, approbation et retour arrière dans un énoncé de projet.

## Prérequis
Adressage/VLAN CCNA, JSON, notions d’idempotence. Python standard facultatif.

## Matériel et données
Dossier local et éditeur. Scénario inventé : trois commutateurs `SW1`, `SW2`, `SW3`; VLAN 10 `MGMT`, VLAN 20 `USERS`; port `Gi0/1` de chaque commutateur attendu en VLAN 20. État actuel : SW1=20, SW2=10, SW3=20. Aucun équipement ni API réelle.

## Étapes
1. Formulez le besoin et les hypothèses, notamment que `Gi0/1` est bien un port d’accès et que le VLAN 20 existe partout.
2. Définissez le modèle JSON attendu (`equipement`, `vlans`, `ports`) et l’état souhaité; utilisez des adresses de documentation si vous en ajoutez.
3. Écrivez un algorithme qui compare l’état réel fictif à l’état souhaité et génère un rapport/diff, sans exécuter de commande.
4. Précisez les tests : JSON valide, hôte connu, VLAN présent, seul SW2 en écart, seconde comparaison conforme sans diff.
5. Définissez les limites : données fictives, aucune authentification, pas de modification, approbation opérateur requise pour un déploiement réel.
6. Documentez le plan de retour arrière : restituer le VLAN d’origine de SW2 (10) seulement après vérification de l’état précédent et autorisation.

## Validation / résultat attendu
L’énoncé permet à un autre apprenant de produire un rapport déterministe; l’écart est unique et identifié sur SW2; les critères et limites sont vérifiables.

## Livrable
Énoncé de mini-projet comprenant besoin, données, étapes, critères d’acceptation, sécurité et retour arrière.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Un état souhaité de VLAN doit être comparé à deux équipements de simulation sans déploiement automatisé.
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
- **Étapes :** Dans GNS3, créez deux IOSvL2 (SW1, SW2) et un VPCS; configurez VLAN 20 manuellement sur les commutateurs, puis relevez `show vlan brief` et `show interfaces status`. Utilisez l’inventaire/état JSON et les assertions de l’énoncé comme comparaison locale; toute proposition reste un plan manuel à valider.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : seul l’écart prévu sur SW2 est détecté, et une seconde comparaison conforme ne montre plus de diff. Si le lab s’écarte autrement, vérifiez le câblage/VLAN et ne lancez pas de configuration distante. Restaurez les deux switches à l’état initial.
