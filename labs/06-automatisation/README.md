# Parcours pratique — Automatisation et programmabilité

Les quatre TP ci-dessous se réalisent localement, dans l’ordre, avec Python 3
et sa bibliothèque standard. Aucun compte, paquet, API externe ou équipement
réel n’est requis. Les simulations n’envoient aucun trafic réseau, sauf le TP
02 : son API est un serveur fictif limité à `127.0.0.1`.

## Séquence

| Ordre | TP | Manipulation principale | Durée |
|---:|---|---|---:|
| 1 | [Contrôleur local](./01-controleurs.md) | Appliquer une intention aux équipements simulés et suivre le trafic | 30–40 min |
| 2 | [JSON et API REST](./02-json-api-rest.md) | Valider JSON et exercer GET/POST/PUT/PATCH/DELETE sur localhost | 35–50 min |
| 3 | [Automatisation de configuration](./03-automatisation-config.md) | Appliquer, vérifier et rejouer un état désiré | 35–45 min |
| 4 | [Télémétrie locale](./04-telemetrie-ia.md) | Calculer des indicateurs et tester une règle d’alerte sur CSV | 30–40 min |

## Démarrage rapide

Ouvrez un terminal dans ce dossier. Chaque fiche fournit les étapes, la
correction exécutable, les résultats/assertions attendus et le nettoyage.

```bash
python3 controleur_local.py
python3 api_locale.py --self-test
python3 automatiser_config.py
python3 analyser_telemetrie.py
```

Les tests unitaires associés peuvent être lancés séparément avec :

```bash
python3 -m unittest -v controleur_local
python3 -m unittest -v api_locale
python3 -m unittest -v automatiser_config
python3 -m unittest -v analyser_telemetrie
```

Les fichiers et scripts sont autonomes. Le TP 02 ferme automatiquement son
serveur de test ; si le mode `--serve` est lancé, interrompez-le avec
`Ctrl-C`. Les états des simulations sont en mémoire et ne persistent pas.
