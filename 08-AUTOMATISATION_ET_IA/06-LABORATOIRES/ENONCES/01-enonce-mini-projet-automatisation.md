**Niveau de difficulté : Intermédiaire**

# TP — Énoncé : mini-projet d’automatisation réseau contrôlée

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Traduire un besoin réseau en état souhaité, contrôles et tests.
- Concevoir une automatisation déclarative qui détecte un écart sans contacter d’équipement.
- Inclure sécurité, approbation et retour arrière dans un énoncé de projet.

## Prérequis
Adressage/VLAN CCNA, JSON, notions d’idempotence. Python standard facultatif.

## Matériel et données
Dossier local et éditeur. Scénario inventé : trois commutateurs `SW1`, `SW2`,
`SW3`; VLAN 10 `MGMT`, VLAN 20 `USERS`; port `Gi0/1` de chaque commutateur
attendu en VLAN 20. État actuel : SW1=20, SW2=10, SW3=20. Le traitement des
données reste local; aucun équipement physique, API ou déploiement automatisé.

## Étapes
1. Formulez le besoin et les hypothèses, notamment que `Gi0/1` est bien un port d’accès et que le VLAN 20 existe partout.
2. Définissez un modèle JSON cohérent pour chaque switch : identifiant,
   liste des VLAN présents et affectation des ports. L’état souhaité et l’état
   observé doivent utiliser la même structure.
3. Écrivez un algorithme qui compare l’état réel fictif à l’état souhaité et génère un rapport/diff, sans exécuter de commande.
4. Précisez les tests : JSON valide, hôte connu, VLAN présent, seul SW2 en écart, seconde comparaison conforme sans diff.
5. Définissez les limites : données fictives, aucune authentification, pas de modification, approbation opérateur requise pour un déploiement réel.
6. Documentez le plan de retour arrière : restituer le VLAN d’origine de SW2 (10) seulement après vérification de l’état précédent et autorisation.

## Validation / résultat attendu
L’énoncé permet à un autre apprenant de produire un rapport déterministe; l’écart est unique et identifié sur SW2; les critères et limites sont vérifiables.

## Livrable
Énoncé de mini-projet comprenant besoin, données, étapes, critères d’acceptation, sécurité et retour arrière.

## Atelier pratique GNS3 — Relever l’état de trois switches

Créez trois IOSvL2 isolés nommés SW1, SW2 et SW3. Sur chacun, créez VLAN 10
et VLAN 20. Configurez `Gi0/1` en access VLAN 20 sur SW1 et SW3, mais en
access VLAN 10 sur SW2. Aucun lien vers un réseau extérieur ni aucune connexion
automatisée n’est nécessaire.

Sur chaque switch, relevez `show vlan brief` et reportez manuellement dans
l’objet JSON local les VLAN disponibles et l’affectation de `Gi0/1`. Comparez
ces valeurs à l’état souhaité. Le script ne doit que lire les données JSON;
toute correction de switch se fait manuellement, après observation.

- **Vérification / attendu :** seul SW2 est signalé, avec le diff VLAN 10 → 20.
  Après correction manuelle et nouvelle collecte, aucun diff ne demeure. Si
  VLAN 20 manque sur un switch, le contrôle doit signaler une erreur au lieu de
  proposer une affectation.
- **Remise à zéro :** restaurez les configurations initiales de la maquette ou
  fermez le projet sans sauvegarder.
