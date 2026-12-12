# TP 04 — Analyser un flux local de télémétrie

## Fiche de TP

- **Niveau :** intermédiaire
- **Durée :** 30 à 40 minutes
- **Scénario :** des mesures d’interface synthétiques indiquent parfois des
  ralentissements. Construire une alerte reproductible sans collecter de
  données sur un vrai réseau.
- **Prérequis :** Python 3, terminal, lecture d’un tableau CSV.
- **Matériel :** `mesures.csv` et Python standard. Aucun service externe ou
  paquet n’est requis.

## Manipulation

1. Affichez les mesures :

   ```bash
   cat mesures.csv
   ```
2. Exécutez l’analyse et observez la moyenne, les critères déclenchés et les
   alertes :

   ```bash
   python3 analyser_telemetrie.py
   ```
3. Lancez les assertions :

   ```bash
   python3 -m unittest -v analyser_telemetrie.py
   ```
4. Changez `CRITERES_REQUIS = 2` en `CRITERES_REQUIS = 1`, relancez le
   programme et comparez le nombre d’alertes. Remettez `= 2`, puis relancez
   les tests. Vous venez de comparer un seuil à un vote multi-indicateurs.
5. Pour chaque ligne, relevez si les critères « utilisation > 85 % »,
   « erreurs > 5/min » et « latence > 30 ms » sont vrais. Comparez au résultat
   du programme.
6. Dans une vraie exploitation, comparez polling et télémétrie en diffusion
   sur la fréquence, le délai de détection, la charge de collecte et la
   complexité de déploiement. N’activez pas de collecte réelle dans ce TP.

## Assertions et correction

Le résultat attendu avec les seuils initiaux est :

- moyenne d’utilisation : `65.0 %` ;
- utilisation supérieure à 85 % : `10:02`, `10:03`, `10:04` ;
- règle d’alerte (au moins deux critères vrais) : `10:03`, `10:04`.

Le script et le CSV fournis constituent la correction exécutable. Les tests
vérifient la moyenne, les alertes et la présence de six mesures. Avec un seul
critère requis, trois alertes apparaissent : `10:02`, `10:03` et `10:04`.

## Mini-correspondance après observation

- Une moyenne résume l’échantillon, mais peut masquer une pointe.
- Le **polling** interroge à intervalle régulier ; sa fréquence limite la
  fraîcheur et ajoute une charge de requêtes.
- Le **streaming** pousse des mesures de façon continue ou rapprochée ; il
  peut réduire le délai, au prix d’un collecteur, d’un transport et d’un
  volume à gérer.
- L’analyse statistique ou l’IA/ML peut signaler une déviation par rapport à
  un profil historique. La qualité et la représentativité des données, les
  faux positifs/négatifs, la dérive, la confidentialité et l’explicabilité
  limitent les résultats ; valider en mode observation avec un humain avant
  toute action.

## Nettoyage

Le script ne modifie pas le CSV. Restaurez `CRITERES_REQUIS = 2` si vous
l’avez modifié ; aucune donnée externe ou état persistant n’est utilisé.
