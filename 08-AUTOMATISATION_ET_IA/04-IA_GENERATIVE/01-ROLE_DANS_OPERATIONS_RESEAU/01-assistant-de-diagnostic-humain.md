**Niveau de difficulté : Intermédiaire**

# TP — Rôle de l’IA générative dans les opérations réseau

## Objectifs
- Distinguer aide à l’analyse, décision humaine et action sur le réseau.
- Évaluer une réponse générée à partir d’un incident fictif.
- Définir des critères d’escalade et de vérification indépendante.

## Prérequis
Notions de dépannage IP et lecture de journaux. Aucun modèle ou service externe requis : l’exercice est un jeu de rôle hors ligne.

## Matériel et données
Éditeur et incident fictif : « VLAN 20 : utilisateurs signalent une perte d’accès depuis 10:15. Le port SW1 Gi0/8 apparaît err-disabled après détection de port-security. Les ports voisins sont stables. » Ne pas inclure de noms, IP publiques ou secrets réels.

## Étapes
1. Écrivez trois tâches où un assistant pourrait aider : résumer les symptômes, proposer des hypothèses à vérifier, transformer une procédure approuvée en checklist.
2. Définissez trois tâches que l’assistant ne doit pas effectuer seul : désactiver la sécurité de port, modifier une configuration de production, déclarer la cause certaine sans preuve.
3. Jouez le rôle de l’assistant et fournissez une réponse avec faits observés, hypothèses, vérifications en lecture seule et questions manquantes.
4. Faites relire la réponse par un pair. Exigez qu’elle distingue le fait `err-disabled` de l’hypothèse d’une violation, et recommande de vérifier les journaux/compteurs et la politique avant toute action.
5. Ajoutez une règle d’escalade : impact multi-utilisateur, incertitude sur sécurité ou absence d’autorisation implique transfert à l’opérateur responsable.
6. Notez les limites : données incomplètes, hallucination possible, fraîcheur inconnue et risque de divulgation si l’on utilise un service non approuvé.

## Validation / résultat attendu
La réponse énonce les faits sans inventer de cause, commence par des vérifications non intrusives, ne propose pas de désactiver les contrôles et réserve l’application à une personne autorisée.

## Livrable
Matrice « tâche assistée / validation humaine / interdiction », réponse de diagnostic et checklist de revue.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Après un port err-disabled observé en laboratoire, l’assistant aide à ordonner des vérifications; l’opérateur reste seul décisionnaire.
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
- **Étapes :** Dans GNS3, câblez VPCS-A–IOSvL2 SW1–R1 IOSv; configurez un port access de test et vérifiez `show interfaces status`/`show port-security interface g0/1` seulement si cette commande existe sur l’image. À défaut, utilisez les sorties fictives déjà données. Soumettez à l’assistant les seuls faits expurgés; n’exécutez aucune recommandation de changement.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : réponse séparant faits et hypothèses, demandant des preuves en lecture seule et escaladant toute incertitude sécurité. Une commande inconnue sur l’image n’est pas supposée disponible. Nettoyez la maquette en retirant l’état err-disabled simulé et en rétablissant le port.
