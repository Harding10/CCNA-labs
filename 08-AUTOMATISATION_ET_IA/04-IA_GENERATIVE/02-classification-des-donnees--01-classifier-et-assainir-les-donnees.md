**Niveau de difficulté : Junior**

# TP — Classifier les données avant usage d’un assistant

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Classer des données opérationnelles selon leur sensibilité.
- Minimiser et anonymiser un extrait avant de le partager.
- Définir ce qui ne doit jamais être transmis à un outil non approuvé.

## Prérequis
Notions de configuration IOS et bonnes pratiques de confidentialité. Exercice entièrement hors ligne.

## Matériel et données
Fiche fictive : `hostname R-CLIENT-ACME`; `interface Gi0/0`; `ip address 203.0.113.17 255.255.255.0`; `username ops secret 9 $9$EXEMPLE`; `snmp-server community ExemplePrivee RW`; `description uplink vers client réel`; `show ip interface brief: Gi0/1 up/up`.

## Étapes
1. Classez chaque ligne : publique/non sensible, interne, confidentielle ou secret. Justifiez selon contexte organisationnel.
2. Repérez impérativement les valeurs à supprimer ou remplacer avant tout partage : secret utilisateur, communauté SNMP, nom client et détails d’infrastructure identifiants.
3. Produisez un extrait minimisé pour demander de l’aide sur une interface :
   ```text
   hostname ROUTEUR-LAB
   interface GigabitEthernet0/0
    ip address 192.0.2.17 255.255.255.0
    description UPLINK-LAB
   ```
   Utilisez les plages de documentation et retirez toutes clés/communautés.
4. Rédigez la question avec le contexte strictement utile : « Que vérifier si cette interface est up/up mais qu’un service n’est pas joignable? »
5. Faites un contrôle final : aucun secret, client, domaine interne, adresse réelle ou identifiant dans l’extrait. Si incertain, ne pas transmettre et utiliser un outil approuvé.
6. Établissez une règle de conservation : ne pas joindre de sauvegarde complète, limiter le texte à l’incident et supprimer la copie de travail selon la politique locale.

## Validation / résultat attendu
Les identifiants sensibles sont exclus; la version assainie conserve seulement les éléments nécessaires à l’analyse et emploie une adresse documentaire.

## Livrable
Tableau de classification, extrait assaini, question minimisée et checklist avant partage.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Un extrait de configuration de test doit être classé et expurgé avant d’être fourni à un assistant approuvé.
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
- **Étapes :** Dans GNS3, relevez sur R1 IOS uniquement `show ip interface brief` et un extrait de configuration d’interface de test; copiez-le dans l’exercice, puis étiquetez chaque champ comme public, interne ou secret. Remplacez secrets/adresses sensibles par des marqueurs fictifs avant tout usage d’assistant; ne connectez aucun service depuis IOS.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : aucune clé, mot de passe, adresse publique ou identité réelle dans le texte transmis; seules les données minimales nécessaires restent. Si un secret a été copié, supprimez la copie et utilisez un nouvel exemple fictif; la configuration IOS du lab ne change pas.
