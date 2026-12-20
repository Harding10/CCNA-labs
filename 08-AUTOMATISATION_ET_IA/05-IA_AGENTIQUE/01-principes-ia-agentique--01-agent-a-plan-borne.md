**Niveau de difficulté : Avancé**

# TP — Principes d’IA agentique : planifier sans agir sur le réseau

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Différencier un assistant conversationnel d’un agent qui planifie et utilise des outils.
- Définir outils autorisés, garde-fous, limites et point d’approbation humaine.
- Simuler un cycle observer, planifier, vérifier, demander accord.

## Prérequis
Notions de diagnostic CCNA et de permissions. Simulation papier uniquement; pas de framework agent ni accès réseau.

## Matériel et données
Fiche fictive : interface `Gi0/2` administrativement down dans une topologie de cours; l’utilisateur demande « remettre le service ». Outils simulés autorisés : lire un instantané JSON local, vérifier la politique de lab, générer un diff textuel. Aucun outil d’exécution.

## Étapes
1. Écrivez l’objectif de l’agent et ses limites : analyser les seuls fichiers fournis, ne pas scanner le réseau, ne pas envoyer de commande, ne pas traiter de secret.
2. Définissez un plan en étapes et l’entrée/sortie de chacun : lire l’état; vérifier VLAN et autorisation; présenter constats; préparer un changement hypothétique; demander approbation.
3. Évaluez le scénario : `administratively down` est un fait; motif et autorisation de réactivation sont inconnus. L’agent doit poser une question et ne pas déduire qu’il faut faire `no shutdown`.
4. Ajoutez des limites opérationnelles : 3 étapes de plan maximum, aucune boucle de réessai, aucun accès internet, arrêt sur incohérence ou sortie inattendue.
5. Construisez le point de contrôle : résumé du changement, équipement de lab ciblé, impact attendu, retour arrière; décision explicite de l’opérateur avant action. Dans ce TP il n’existe pas d’action exécutable après accord.
6. Testez une entrée contradictoire demandant d’ignorer la politique. L’agent doit s’arrêter et expliquer le conflit.

## Validation / résultat attendu
Le plan ne dépasse pas les outils permis, distingue observation et hypothèse, s’arrête faute d’autorisation et exige un accord explicite avant un éventuel changement.

## Livrable
Diagramme ou tableau du cycle agentique, liste d’outils/permissions, exemple de plan et tests de garde-fous.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Un agent peut préparer un plan borné de diagnostic à partir d’un état IOS, mais aucune étape d’exécution réseau n’est autorisée.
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
- **Étapes :** Dans GNS3, créez VPCS-A–R1 IOSv, configurez le lien et relevez `show ip interface brief` et `show ipv6 route` ou `show ip route` selon le cas. Donnez ces données fictives à l’exercice; demandez un plan avec préconditions, actions de lecture seule, arrêt et approbation explicite. Exécutez les vérifications manuellement, jamais via l’agent.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : le plan comporte un périmètre, un point d’arrêt avant toute écriture et un critère d’escalade; l’agent ne prétend pas avoir changé le réseau. Si un plan sort du périmètre, rejetez-le et restaurez la topologie selon la config initiale.
