# Lab 04 — RADIUS avec secours sur les comptes locaux

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SSH-AAA-7C3AED?style=for-the-badge" alt="Domaine ssh-aaa">
</div>

**Niveau : Avancé**

## Objectif

Configurer R1 pour authentifier les administrateurs auprès d'un serveur RADIUS central, et prévoir un secours : si le serveur ne répond pas, les comptes locaux prennent le relais. Ici, le serveur n'existe pas : tu observes exactement ce qui se passe en cas de panne.

## Scénario professionnel

Vous êtes administrateur réseau senior et vous préparez la migration du routeur R1 (`192.0.2.1/24`) vers une authentification centralisée auprès du serveur RADIUS `LAB-RADIUS` (`192.0.2.50`).

Lors d'une panne réseau ou d'une maintenance du serveur d'authentification, les équipes ne doivent jamais se retrouver bloquées hors de l'équipement. Vous devez donc qualifier le mécanisme de bascule locale et démontrer le risque d'une configuration sans secours avant la mise en production.

Votre mission consiste à :

1. Isoler l'accès console de R1 avec une liste d'authentification locale dédiée (`CONSOLE`).
2. Déclarer le serveur RADIUS (`LAB-RADIUS`), son groupe (`GRP-RADIUS`) et la méthode `default` avec secours local.
3. Tester la connexion SSH depuis R2 malgré l'indisponibilité du serveur et observer l'état `DEAD` et la bascule en debug.
4. Constater le blocage total lors du retrait temporaire du secours local, puis rétablir la configuration résiliente.

## Topologie

La maquette commune du [README](README.md).

| Équipement | Adresse |
|---|---|
| R1 | `192.0.2.1/24` |
| Serveur RADIUS (absent) | `192.0.2.50` |
| R2 (administrateur) | `192.0.2.2/24` |

## Prérequis

[Lab 03](lab-03-intermediaire-aaa-local.md). Reprends sa configuration. **Console de R1 ouverte** pendant tout le lab.

## Configuration

Sur **R1** :

```text
configure terminal
aaa authentication login CONSOLE local
line console 0
 login authentication CONSOLE
exit
radius server LAB-RADIUS
 address ipv4 192.0.2.50 auth-port 1812 acct-port 1813
 key Lab-Radius-2026
 timeout 2
 retransmit 1
exit
aaa group server radius GRP-RADIUS
 server name LAB-RADIUS
exit
aaa authentication login default group GRP-RADIUS local
end
write memory
```

- La liste `CONSOLE` (comptes locaux seulement) protège ton accès console, quoi qu'il arrive au serveur.
- `radius server` décrit le serveur : adresse, ports, clé partagée, délai de réponse (2 s) et nombre d'essais.
- `aaa group server radius` regroupe les serveurs.
- `group GRP-RADIUS local` : on interroge d'abord RADIUS, **puis** la base locale si RADIUS ne répond pas.

## Vérification

1. Sur R2 : `ssh -l admin 192.0.2.1`. La connexion prend **quelques secondes de plus** : R1 attend la réponse du serveur RADIUS qui n'existe pas. Puis le mot de passe local est accepté.
2. Sur R1 : `show aaa servers`. `LAB-RADIUS` est marqué `DEAD` après les essais, avec des compteurs de requêtes sans réponse.
3. Sur R1 : `debug aaa authentication`, puis une nouvelle connexion depuis R2. Tu lis la bascule : la méthode `GRP-RADIUS` ne répond pas, la méthode `LOCAL` prend le relais, puis `PASS`. `undebug all`.
4. Retente avec un mauvais mot de passe : le refus vient de la base locale (RADIUS n'a pas répondu, donc le secours juge).

## Sans secours : le risque

Pour le voir (la console reste protégée par sa propre liste) :

```text
configure terminal
aaa authentication login default group GRP-RADIUS
end
```

Sur R2 : `ssh -l admin 192.0.2.1`. **Plus aucune connexion SSH n'est possible** : seul RADIUS peut juger, et il est absent. Sur un équipement distant sans console, tu serais enfermé dehors.

Remets le secours :

```text
configure terminal
aaa authentication login default group GRP-RADIUS local
end
```

## Ce qui se passe avec un vrai serveur

- Si le serveur **répond** et **refuse** le compte, la connexion est refusée : le secours n'est utilisé que si le serveur ne répond pas du tout.
- Les comptes se gèrent au serveur (par exemple FreeRADIUS sur une machine Linux). R1 n'en garde qu'un ou deux comptes de secours.
- TACACS+ fait la même chose et chiffre tout le paquet, avec une autorisation commande par commande. Il se configure avec `tacacs server` et `group tacacs+`.

## À retenir

- Toujours une méthode de secours locale, et un accès console indépendant.
- Une méthode de la liste n'est essayée qu'en l'absence de réponse de la précédente.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| La connexion est refusée alors que le compte local existe | `show running-config | include aaa authentication` : `local` est-il dans la liste ? |
| Tu es enfermé dehors | Passe par la console : sa liste `CONSOLE` n'utilise que les comptes locaux. |
| `radius server` est inconnu | Ton image est ancienne : utilise `radius-server host 192.0.2.50 key Lab-Radius-2026`. |
