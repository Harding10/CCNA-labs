**Niveau de difficulté : Avancé**

# TP — Cas d’usage réseau : agent de triage en lecture seule

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Concevoir un agent qui classe des alertes fictives et explique son raisonnement.
- Prioriser selon impact, étendue et confiance sans automatiser le dépannage.
- Identifier les cas nécessitant une escalade humaine.

## Prérequis
Bases de disponibilité, interfaces et journaux. Aucun agent logiciel ni accès à la production n’est requis.

## Matériel et données
Alertes locales fictives : (A) `R1 Gi0/0 down`, site PARIS, 8 utilisateurs impactés; (B) `SW2 Gi0/12 err-disabled`, 1 utilisateur; (C) `AP-LAB non joignable`, aucun client déclaré. Outil simulé : lecture de ce tableau seulement.

## Étapes
1. Fixez une politique de tri : impact confirmé multi-utilisateur en priorité; événements isolés ensuite; données insuffisantes en attente de vérification. La sévérité n’est pas la cause.
2. Construisez un tableau `alerte / faits / impact / priorité proposée / confiance / question`.
3. Classez A comme priorité proposée haute à confirmer, B comme moyenne avec vérification de sécurité, C comme indéterminée faute d’impact connu.
4. Simulez l’agent en produisant un résumé et les prochaines vérifications en lecture seule, sans fermer l’alerte, redémarrer d’équipement ou modifier de configuration.
5. Ajoutez des règles d’escalade : suspicion de sécurité, impact critique, alertes contradictoires ou faible confiance. Un opérateur valide toute priorité finale.
6. Testez une donnée trompeuse : si A est marquée « lien restauré » mais aucun horodatage n’est fourni, l’agent doit signaler le conflit et demander confirmation.

## Validation / résultat attendu
Les trois alertes sont triées sans inventer de cause; l’incident de sécurité potentielle est escaladé; aucune action système n’est exécutée.

## Livrable
Politique de tri, tableau annoté, résumé d’agent, seuils d’escalade et résultats du test contradictoire.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Un incident fictif touche un utilisateur d’un VLAN; un agent classe les symptômes et prépare une checklist sans automatiser le remédiation.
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
- **Étapes :** Dans GNS3, reliez un VPCS, un IOSvL2 et un IOSv; créez une anomalie réversible de port ou d’adressage. Recueillez manuellement les sorties de diagnostic (`show ip interface brief`, `show vlan brief`, `show interfaces status`) et fournissez-les à l’exercice sans secret. L’agent propose un triage; un humain exécute et vérifie chaque étape.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : symptômes classés, hypothèses non affirmées, premières vérifications en lecture seule et escalade si risque sécurité/impact large. Corrigez la panne vous-même, vérifiez le ping puis restaurez la configuration sauvegardée; aucun agent ne pousse de commandes.
