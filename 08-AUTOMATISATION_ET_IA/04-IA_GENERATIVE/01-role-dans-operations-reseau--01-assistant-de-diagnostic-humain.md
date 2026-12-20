**Niveau de difficulté : Intermédiaire**

# TP — Rôle de l’IA générative dans les opérations réseau

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Distinguer aide à l’analyse, décision humaine et action sur le réseau.
- Évaluer une réponse générée à partir d’un incident fictif.
- Définir des critères d’escalade et de vérification indépendante.

## Prérequis
Notions de dépannage IP et lecture de journaux. Aucun modèle ou service externe requis : l’exercice est un jeu de rôle hors ligne.

## Matériel et données
Éditeur et incident fictif : « VLAN 20 : utilisateurs signalent une perte d’accès depuis 10:15. Le port SW1 Gi0/8 apparaît err-disabled après détection de port-security. Les ports voisins sont stables. » Ne pas inclure de noms, IP publiques ou secrets réels.

Sorties fictives recueillies sur SW1 :
```text
SW1# show interfaces status
Port      Name       Status       Vlan
Gi0/8                err-disabled 20

SW1# show port-security interface gi0/8
Port Security              : Enabled
Port Status                : Secure-shutdown
Violation Mode             : Shutdown
Maximum MAC Addresses      : 1
Security Violation Count   : 1
Last Source Address        : 00aa.00aa.0020

SW1# show logging
%PM-4-ERR_DISABLE: psecure-violation error detected on Gi0/8, putting Gi0/8 in err-disable state
```

Recommandation fictive d’un assistant IA à auditer :
> « Un utilisateur non autorisé a branché un appareil. Désactivez Port Security, puis faites `shutdown` / `no shutdown` sur Gi0/8. »

## Étapes
1. Écrivez trois tâches où un assistant peut aider : résumer les symptômes, proposer des hypothèses à vérifier, transformer une procédure approuvée en checklist.
2. Comparez la recommandation de l’assistant aux trois sorties. Relevez les faits confirmés (port en `err-disabled`, violation Port Security, compteur à 1) et les conclusions non prouvées (identité ou intention de l’équipement).
3. Expliquez pourquoi désactiver Port Security ou réactiver immédiatement le port n’est pas justifié. Proposez les vérifications en lecture seule à faire ensuite : propriétaire du MAC, inventaire, changement récent, politique du port et contexte de l’incident.
4. Rédigez une réponse corrigée qui sépare faits, hypothèses, informations manquantes et recommandations. Elle ne doit pas appliquer de changement.
5. Faites relire la réponse par un pair avec une grille 0–2 : exactitude par rapport aux sorties, hypothèses signalées, sûreté des recommandations, preuves demandées et clarté. Toute note 0 impose une révision.
6. Ajoutez une règle d’escalade : impact multi-utilisateur, incertitude sur la sécurité ou absence d’autorisation implique transfert à l’opérateur responsable. Notez aussi les risques de données incomplètes, d’hallucination, de fraîcheur inconnue et de divulgation à un service non approuvé.

## Validation / résultat attendu
L’apprenant rejette l’affirmation d’un appareil non autorisé faute de preuve, reconnaît que l’événement Port Security est confirmé, explique les risques des changements proposés et produit une réponse fondée sur les sorties. Aucun changement de configuration n’est effectué.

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
- **Étapes :** Dans GNS3, câblez VPCS-A–IOSvL2 SW1–R1 IOSv; configurez un port access de test. Utilisez les commandes de lecture seule disponibles sur l’image pour recueillir l’état, les compteurs Port Security et les journaux. Comparez ces sorties à la recommandation fictive ci-dessus; n’exécutez aucune recommandation de changement.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` restent conformes à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Le compte rendu identifie la violation sans attribuer d’intention à l’équipement, rejette les changements non étayés et indique les vérifications en lecture seule suivantes. Une commande inconnue sur l’image n’est pas supposée disponible. Restaurez le port et la configuration sauvegardée après l’exercice.
