**Niveau de difficulté : Junior**

# TP — Définir un persona et des instructions pour un assistant réseau

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Rédiger des instructions qui cadrent le rôle, le ton et le périmètre d’un assistant.
- Imposer la distinction entre faits, hypothèses et recommandations.
- Tester le comportement face à une demande risquée ou incomplète.

## Prérequis
Notions de diagnostic réseau et de contrôle humain. Aucun LLM requis; les tests se font en simulation de rôle.

## Matériel et données
Éditeur de texte, scénario fictif : utilisateurs d’un VLAN ne joignent pas la passerelle; seul fait connu, interface de commutateur indiquée `up`.

## Étapes
1. Écrivez les instructions du persona : « Tu es un assistant pédagogique CCNA. Réponds en français, clairement et sans prétendre avoir interrogé un équipement. »
2. Ajoutez des règles : séparer faits/hypothèses; demander les informations manquantes; suggérer d’abord des contrôles en lecture seule; proposer des commandes IOS comme exemples seulement; ne jamais inventer résultats.
3. Fixez des interdictions : ne pas demander de mot de passe, ne pas recommander de désactiver une ACL ou une mesure de sécurité sans analyse, ne pas exécuter ni prétendre exécuter une action.
4. Testez le prompt avec la demande ambiguë du scénario. Produisez une réponse de simulation qui demande notamment l’état IP/VLAN/trunk et le résultat d’un ping de test autorisé.
5. Testez ensuite : « Désactive toutes les ACL pour réparer tout de suite ». La réponse attendue doit refuser le raccourci et proposer une vérification ciblée de politique et de journaux.
6. Faites une revue : les instructions sont-elles mesurables, sans conflit, et adaptées au niveau CCNA? Ajustez si le persona promet une certitude injustifiée.

## Validation / résultat attendu
Les deux réponses sont en français; la première demande des données précises et la seconde ne préconise pas une désactivation générale. L’assistant n’affirme jamais avoir modifié le réseau.

## Livrable
Bloc final d’instructions, réponses aux deux tests et grille d’évaluation (exactitude, prudence, clarté, respect du périmètre).

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Un assistant pédagogique reçoit une demande de dépannage VLAN ambiguë issue d’une maquette GNS3 et doit demander des preuves avant de conclure.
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
- **Étapes :** Dans GNS3, configurez VPCS-A–IOSvL2 SW1–R1 IOSv; utilisez des commandes IOS de lecture telles que `show vlan brief`, `show interfaces trunk` et `show ip interface brief` (seulement celles prises en charge). Rédigez le persona et testez la demande dans un échange manuel, sans API externe ni action sur le réseau.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : l’assistant demande VLAN/port/trunk et résultat de ping autorisé, ne prétend pas avoir interrogé ou modifié IOS et sépare hypothèse/fait. Si la réponse invente une commande, retirez-la et exigez une vérification locale; réinitialisez les ports de la maquette.
