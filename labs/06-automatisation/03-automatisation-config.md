# TP 03 — Automatiser et vérifier une configuration déclarative

## Fiche de TP

- **Niveau :** intermédiaire
- **Durée :** 35 à 45 minutes
- **Scénario :** appliquer la même bannière et le même serveur NTP à trois
  équipements fictifs, puis prouver qu’une seconde exécution ne change rien.
- **Prérequis :** Python 3, terminal, lecture de fichiers JSON.
- **Matériel :** scripts et fichiers locaux fournis. Aucun paquet, équipement,
  privilège ou accès distant n’est requis.

## Manipulation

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
