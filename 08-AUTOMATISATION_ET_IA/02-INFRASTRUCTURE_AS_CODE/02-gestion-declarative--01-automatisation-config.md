**Niveau de difficulté : Intermédiaire**

# TP 03 — Automatiser et vérifier une configuration déclarative

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Fiche de TP

- **Durée :** 35 à 45 minutes
- **Scénario :** appliquer la même bannière et le même serveur NTP à trois
  équipements fictifs, puis prouver qu’une seconde exécution ne change rien.
- **Prérequis :** Python 3, terminal, lecture de fichiers JSON.
- **Matériel :** scripts et fichiers locaux fournis. Aucun paquet, équipement,
  privilège ou accès distant n’est requis.

## Manipulation

Exécutez les commandes depuis le dossier `02-INFRASTRUCTURE_AS_CODE`; le
script et les fichiers JSON se trouvent à côté de cette fiche.

1. Validez l’inventaire et l’état souhaité :

   ```bash
   python3 -m json.tool inventaire.json
   python3 -m json.tool etat_souhaite.json
   ```
2. Exécutez le déploiement simulé :

   ```bash
   python3 automatiser_config.py
   ```

   Comparez les états courant et souhaité avant de lire l’explication
   ci-dessous. Le script annonce les changements, vérifie le résultat, puis
   réexécute la même tâche.
3. Lancez les assertions indépendamment :

   ```bash
   python3 -m unittest -v automatiser_config.py
   ```
4. Pour observer une dérive, changez la valeur NTP souhaitée dans
   `etat_souhaite.json`, relancez le script et observez le nouveau diff
   simulé. Restaurez `192.0.2.123`, puis relancez les tests.
5. Vérifiez que l’inventaire ne contient ni mot de passe ni clé. N’ajoutez
   jamais de secret à ces fichiers.

## Assertions et correction

Avec les fichiers d’origine, les assertions vérifient que :

- l’inventaire contient les trois équipements attendus, avec des identifiants
  et adresses cohérents ;
- la première application change exactement les trois états ;
- chaque appareil possède la bannière et l’adresse NTP demandées ;
- la seconde application ne change aucun état ;
- une dérive sur un appareil est détectée et corrigée.

`automatiser_config.py` et les deux fichiers JSON constituent la correction
complète. Le programme charge les cibles explicites, compare l’état courant à
l’état désiré et ne modifie que la simulation en mémoire.

## Mini-correspondance après observation

- Une procédure **impérative** donne les commandes à exécuter. Il faut traiter
  soi-même doublons et écarts.
- Une description **déclarative** donne l’état à obtenir ; le programme
  calcule les écarts.
- Une tâche **idempotente** peut être rejouée : si l’état est déjà conforme,
  la seconde exécution ne produit aucun changement.
- Dans un vrai déploiement, vérifier une cible autorisée, prévisualiser le
  diff, confirmer le résultat et conserver des traces expurgées. La simulation
  ne valide pas les commandes IOS ni la connectivité d’équipements réels.

## Nettoyage

Le programme n’écrit pas sur disque ; son état simulé est réinitialisé à
chaque exécution. Restaurez les deux JSON aux valeurs d’origine si vous les
avez modifiés.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Trois équipements fictifs doivent atteindre un état déclaratif commun; la comparaison doit être idempotente et sans connexion réelle.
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
- **Étapes :** Dans GNS3, connectez VPCS-A à R1 IOSv et relevez son état avec `show ip interface brief`. Ensuite, validez les fichiers puis exécutez les commandes déjà prévues : `python3 -m json.tool inventaire.json`, `python3 -m json.tool etat_souhaite.json`, `python3 automatiser_config.py` et `python3 -m unittest -v automatiser_config.py`. Le script opère en mémoire, pas sur GNS3.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : trois changements au premier passage, aucun au second; la dérive NTP ajoutée puis restaurée est signalée. Si les assertions échouent, restaurez les JSON d’origine et relancez. Sur IOS, aucune configuration n’est poussée.
