**Niveau de difficulté : Intermédiaire**

# TP — Gestion automation-based : détecter un écart par données

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Transformer un état réseau simulé en données comparables.
- Appliquer une vérification reproductible et idempotente.
- Séparer la détection, la proposition et l’application d’un changement.

## Prérequis
Bases Python ou lecture de JSON; notions VLAN et interfaces. Les données sont locales et fictives.

## Matériel et données
Python 3 standard, éditeur. État observé : `{"hostname":"SW1","vlans":[10,20],"ports":{"Gi0/1":10,"Gi0/2":99}}`. État souhaité : `{"hostname":"SW1","vlans":[10,20],"ports":{"Gi0/1":10,"Gi0/2":20}}`.

## Étapes
1. Enregistrez les deux objets en fichiers JSON (`observe.json`, `souhaite.json`) et vérifiez-les avec `python3 -m json.tool`.
2. Écrivez un petit contrôle qui compare les ports et affiche seulement les écarts. Exemple de logique :
   ```python
   for port, vlan in souhaite["ports"].items():
       actuel = observe["ports"].get(port)
       if actuel != vlan:
           print(f"ÉCART {port}: VLAN {actuel} -> {vlan}")
   ```
3. Exécutez mentalement ou en Python : un seul écart doit apparaître, sur `Gi0/2`, de 99 vers 20.
4. Ajoutez un précontrôle : le VLAN 20 doit figurer dans `vlans`; si absent, arrêter et signaler plutôt que créer silencieusement une dépendance.
5. Réexécutez avec l’état observé aligné sur l’état souhaité. Le rapport doit être vide : c’est le comportement idempotent attendu.
6. Produisez un plan lisible (diff) et exigez une validation humaine avant de convertir l’écart en commandes IOS. N’exécutez pas ces commandes sur un appareil réel.

## Validation / résultat attendu
La comparaison ne signale que `Gi0/2`; l’état conforme donne zéro changement; le précontrôle bloque une référence à un VLAN inexistant. La détection n’applique rien.

## Livrable
Les JSON d’entrée, le script ou pseudo-code, la sortie de comparaison et un plan de changement validable.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** L’équipe d’exploitation compare une mesure d’interface à un seuil documenté pour décider si une revue humaine est nécessaire.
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
- **Étapes :** Dans GNS3, reliez VPCS-A à R1 IOSv, configurez le lien de test, puis relevez `show interfaces g0/0` et `show ip interface brief`. Reportez uniquement les mesures utiles dans le tableau de données fourni; calculez le seuil selon la règle de la leçon, sans action automatique sur IOS.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : état et compteur concordent avec les sorties IOS; un seuil dépassé déclenche une vérification, pas une modification. Vérifiez câble, IP et erreurs d’interface; rétablissez la configuration initiale après l’essai.
