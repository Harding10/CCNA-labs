# Lab 03 — AAA local : qui est connecté, et que peut-il faire ?

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SSH-AAA-7C3AED?style=for-the-badge" alt="Domaine ssh-aaa">
</div>

**Niveau : Intermédiaire**

## Objectif

Passer à un modèle d'authentification AAA avec la base de comptes locale : deux utilisateurs aux droits différents, un administrateur et un simple observateur.

## Scénario professionnel

Vous êtes administrateur réseau et vous devez structurer les droits d'accès sur le routeur R1 (`192.0.2.1/24`) avant la mise en place ultérieure d'un serveur centralisé.

Votre équipe comprend deux profils : l'administrateur `admin` disposant de tous les droits (privilège 15) et un profil en consultation seule `lecture` (privilège 1) réservé au support pour la vérification sans modification de configuration.

Votre mission consiste à :

1. Créer le compte `lecture` (privilège 1) sur R1 en conservant une session console ouverte de secours.
2. Activer `aaa new-model` avec l'authentification et l'autorisation `exec` basées sur la base locale.
3. Rattacher les listes de méthodes AAA aux lignes VTY de R1.
4. Vérifier depuis R2 la différence de droits entre `admin` et `lecture` et observer l'échange avec `debug aaa authentication`.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[Lab 02](lab-02-intermediaire-durcir-acces.md). Reprends la configuration du lab 02 sur R1, SW1, R2 et R3.

**Garde une session console de R1 ouverte pendant tout le lab :** une erreur d'AAA peut te verrouiller dehors, et la console permet de revenir en arrière.

## Configuration

Sur **R1** :

```text
configure terminal
username lecture privilege 1 secret Lab-Lecture-2026
aaa new-model
aaa authentication login default local
aaa authorization exec default local
line vty 0 4
 login authentication default
 authorization exec default
end
write memory
```

Les comptes **doivent exister avant** `aaa new-model`, sinon plus personne ne peut se connecter.

- `aaa new-model` active le modèle AAA.
- `aaa authentication login default local` : pour se connecter, on vérifie la base locale.
- `aaa authorization exec default local` : le niveau de privilège donné à l'ouverture de session est celui du compte (`privilege 15` pour `admin`, `1` pour `lecture`).

## Vérification

1. Sur R2 : `ssh -l admin 192.0.2.1`. Tu arrives sur `R1#` : mode privilégié direct. `configure terminal` fonctionne. `exit`.
2. Sur R2 : `ssh -l lecture 192.0.2.1` (`Lab-Lecture-2026`). Tu arrives sur `R1>` : mode utilisateur.
3. Toujours en `lecture` : `show version` marche, `show running-config` est refusé, `configure terminal` est refusé. `enable` demande le mot de passe d'`enable secret`.
4. Sur R1 : `show users`. Les sessions ouvertes et le compte de chacune.
5. Sur R1 : `show aaa user all` (selon l'image) ou `show running-config | section aaa` : la configuration AAA.
6. Sur R1 : `debug aaa authentication`. Reconnecte-toi depuis R2 : tu vois la liste de méthodes `default` interrogée et la réponse `PASS`. Arrête avec `undebug all`.

## Niveaux de privilège

| Niveau | Droits |
|---|---|
| 0 | Quelques commandes (`logout`, `exit`, `help`) |
| 1 | Mode utilisateur : consultation limitée (`R1>`) |
| 15 | Mode privilégié complet (`R1#`) |

## À retenir

AAA répond à trois questions : **Authentication** (qui es-tu ?), **Authorization** (que peux-tu faire ?), **Accounting** (qu'as-tu fait ?). Ce lab couvre les deux premières, avec une base locale. Le lab suivant l'étend à un serveur central.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Personne ne peut se connecter en SSH | Les comptes existent-ils (`show running-config | include username`) ? Tu peux toujours entrer par la console, qui utilise la méthode `default`. |
| `lecture` arrive en mode privilégié | `aaa authorization exec default local` est-il présent ? |
| Les lignes VTY ignorent AAA | `login authentication default` est-il bien dans `line vty 0 4` ? |

**Suite : [lab 04](lab-04-avance-radius-secours-local.md).**
