# TP 01 — Piloter un réseau avec un contrôleur local simulé

## Fiche de TP

- **Niveau :** intermédiaire
- **Durée :** 30 à 40 minutes
- **Scénario :** l’équipe veut appliquer une politique d’isolation au réseau
  invité de SW1 et SW2 sans faire passer le trafic utilisateur par le
  contrôleur.
- **Prérequis :** Python 3, terminal, lecture élémentaire d’une sortie CLI.
- **Matériel :** aucun équipement ni paquet externe. Le script ne crée aucun
  socket et ne contacte aucun réseau ; il simule les équipements en mémoire.

## Manipulation

Depuis ce dossier, exécutez :

```bash
python3 controleur_local.py
```

Le script affiche l’état initial, l’intention transmise au contrôleur, les
changements appliqués par celui-ci, puis un chemin de données entre deux
postes. Observez la différence entre les liens de gestion du contrôleur et le
chemin emprunté par les paquets.

Refaites la manipulation en changeant `vlan_invites` de `30` à `40` dans
`POLITIQUE` au début du script. Relancez-le et vérifiez que seule la
configuration simulée change, pas le chemin de transfert. Remettez ensuite la
valeur `30` et relancez les assertions :

```bash
python3 -m unittest -v controleur_local
```

## Assertions et correction

Résultat attendu avec la valeur initiale :

- SW1 et SW2 reçoivent la politique `vlan_invites: 30`.
- Le trafic `PC-A -> PC-B` suit `PC-A -> SW1 -> SW2 -> PC-B`.
- Le contrôleur ne figure pas sur ce chemin.
- Les trois assertions intégrées au script réussissent.

Le script est la correction exécutable : `appliquer_politique` traduit
l’intention commune en état sur les deux commutateurs ; `chemin_donnees`
simule le transfert sans passer par le contrôleur. Toute assertion en échec
signale un résultat différent de celui attendu.

## Mini-correspondance après observation

- **Plan de données :** le transfert simulé `PC-A -> SW1 -> SW2 -> PC-B`.
- **Plan de contrôle :** les décisions locales représentées par la table de
  transfert de chaque commutateur.
- **Plan de gestion :** l’intention envoyée au contrôleur et la configuration
  appliquée aux commutateurs.
- **Northbound :** interface logique entre l’application et le contrôleur,
  représentée ici par l’appel `appliquer_politique`.
- **Southbound :** canal logique du contrôleur vers les équipements,
  représenté par la mise à jour des objets SW1/SW2.
- **Underlay / overlay / fabric :** connectivité physique de base / réseau
  logique superposé / ensemble intégré d’équipements et de liens. Cette
  simulation ne met pas en œuvre de protocole d’overlay.

Un contrôleur fournit une vue logique commune ; il n’est pas nécessairement
dans le chemin des paquets. Une panne de contrôleur peut bloquer de nouveaux
changements sans interrompre le transfert déjà installé. Cette maquette ne
simule ni protocole constructeur ni haute disponibilité.

## Nettoyage

Aucun fichier d’état n’est créé. Quittez le script ; son état simulé disparaît
avec le processus.
