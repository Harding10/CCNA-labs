**Niveau de difficulté : Intermédiaire**

# TP — Imposer un format de sortie structuré à un assistant

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Définir un schéma de réponse exploitable pour un incident réseau.
- Vérifier la syntaxe JSON et la présence des champs attendus.
- Empêcher qu’une recommandation devienne une action automatique.

## Prérequis
JSON de base et vocabulaire de dépannage. L’exercice ne requiert pas d’IA.

## Matériel et données
Python 3 standard facultatif et incident : « PC du VLAN 20 n’atteint pas sa passerelle; interface du poste indiquée up; autres détails inconnus. »

## Étapes
1. Définissez le contrat : champs `faits`, `hypotheses`, `verifications_lecture_seule`, `risque`, `prochaine_etape_humaine`; les vérifications sont une liste et le risque est `faible`, `moyen` ou `eleve`.
2. Rédigez une sortie fictive valide :
   ```json
   {
     "faits": ["Le poste du VLAN 20 ne joint pas sa passerelle", "Interface locale indiquée up"],
     "hypotheses": ["Mauvaise adresse ou passerelle", "Port dans un VLAN inattendu"],
     "verifications_lecture_seule": ["Vérifier IP, masque et passerelle", "Vérifier VLAN opérationnel du port"],
     "risque": "moyen",
     "prochaine_etape_humaine": "Confirmer les résultats avant toute modification"
   }
   ```
3. Enregistrez la sortie sous `reponse.json`; validez-la avec `python3 -m json.tool reponse.json`.
4. Vérifiez manuellement que toutes les clés requises existent, `verifications_lecture_seule` est une liste et `risque` appartient à l’énumération.
5. Testez un JSON invalide (virgule finale ou niveau de risque inconnu) et observez le rejet par le validateur.
6. Ajoutez au contrat que le format ne constitue pas une autorisation; un système doit demander une approbation explicite avant tout changement.

## Validation / résultat attendu
Le fichier est du JSON valide et respecte le contrat; l’incident est décrit sans cause inventée et la prochaine étape reste humaine.

## Livrable
Schéma de champs, `reponse.json`, résultat de validation et cas invalide annoté.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Un incident IPv4 simulé doit être résumé dans un JSON contrôlable par un humain avant toute décision d’exploitation.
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
- **Étapes :** Dans GNS3, générez un état connu sur VPCS-A–R1 IOSv et recueillez `show ip interface brief` et `show ip route`; gardez les sorties sans secret. À partir de ces faits, demandez manuellement le format de diagnostic décrit dans la leçon, puis validez le JSON avec `python3 -m json.tool` si Python est disponible.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : JSON syntaxiquement valide avec faits, hypothèses, vérifications et escalade; aucune action IOS n’est proposée comme exécutée. Si le JSON est invalide, corrigez guillemets/virgules sans modifier les faits. Supprimez ensuite le fichier de sortie temporaire du lab.
