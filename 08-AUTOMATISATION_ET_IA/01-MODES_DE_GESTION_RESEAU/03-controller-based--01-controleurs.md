**Niveau de difficulté : Intermédiaire**

# TP 01 — Piloter un réseau avec un contrôleur local simulé

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Fiche de TP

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

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** Un contrôleur local simulé signale une différence d’état pour un lien de laboratoire; l’opérateur doit valider l’intention avant toute action.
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
- **Étapes :** Dans GNS3, créez VPCS-A–R1 IOSv, configurez l’adresse de test, puis collectez manuellement `show ip interface brief` et `show running-config interface g0/0`. Saisissez ces valeurs dans le modèle fictif de contrôleur présenté dans la leçon; n’ajoutez pas d’API ou de fonction GNS3 non documentée.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : les observations concordent avec G0/0 up/up; tout écart est classé puis revu humainement. Si ping échoue, vérifiez adressage/câble. Réinitialisez le modèle simulé et restaurez R1 avec `default interface g0/0` si nécessaire.
