# Lab 01 — Syslog local

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SYSLOG-NTP-7C3AED?style=for-the-badge" alt="Domaine syslog-ntp">
</div>

**Niveau : Junior**

## Objectif

Comprendre comment un routeur journalise ses événements : horodatage, niveau de gravité, mémoire tampon, et ce qui s'affiche sur la console.

## Scénario professionnel

Vous êtes technicien réseau junior et l'équipe d'exploitation vous confie la mise en service d'un nouveau routeur R1. Lors des premières interventions, les messages d'état saturent la console alors que l'équipe souhaite conserver un historique exploitable en mémoire.

Votre mission consiste à :

1. Activer l'horodatage des journaux et configurer le tampon mémoire local sur R1.
2. Filtrer le niveau de gravité affiché sur la console pour limiter le bruit.
3. Générer des changements d'état sur `Loopback1` et consulter les journaux avec `show logging`.
4. Ajuster le niveau console et vérifier l'affichage des messages lors des sessions distantes.

## Topologie

Un seul routeur.

```text
R1  (Loopback1)
```

## Prérequis

[Switch de base, lab 01](../03-Switch-de-base/lab-01-junior-configuration-switch.md).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
service timestamps log datetime msec localtime show-timezone
logging buffered 16384 informational
logging console warnings
interface Loopback1
 ip address 10.10.10.1 255.255.255.255
end
write memory
```

**Explication :**

- `service timestamps log datetime msec ...` : chaque message porte la date et l'heure.
- `logging buffered 16384 informational` : garde en mémoire (16 Ko) les messages jusqu'au niveau 6.
- `logging console warnings` : n'affiche sur la console que les niveaux 0 à 4, pour ne pas la noyer.

## Vérification

1. Génère des événements : `interface Loopback1`, `shutdown`, puis `no shutdown`.
2. La console n'affiche **rien** : ces événements sont de niveau 5, plus bas que `warnings` (4).
3. `show logging` : l'état de la journalisation en tête (niveaux, nombre de messages), puis les messages en mémoire. Tu lis par exemple :

```text
%LINK-5-CHANGED: Interface Loopback1, changed state to administratively down
%LINEPROTO-5-UPDOWN: Line protocol on Interface Loopback1, changed state to down
```

   Un message se lit : `%FACILITÉ-NIVEAU-MNÉMONIQUE: texte`. Ici, `5` est le niveau (notification).
4. Fais apparaître ces messages sur la console : `logging console notifications`, puis `shutdown` / `no shutdown` sur `Loopback1`. Cette fois, ils s'affichent.
5. Sur une connexion à distance (SSH ou Telnet), les messages ne s'affichent pas tant que tu n'as pas tapé `terminal monitor`.
6. Efface le tampon : `clear logging`. `show logging` est vide.
7. Repère la date de chaque message : si l'horloge de R1 n'est pas réglée, la date est fausse. C'est ce que le lab NTP corrige.

## Le sens du niveau

| Commande | Effet |
|---|---|
| `logging console <niveau>` | Messages affichés sur la console |
| `logging buffered <taille> <niveau>` | Messages gardés en mémoire |
| `logging monitor <niveau>` | Messages sur les sessions distantes (avec `terminal monitor`) |
| `logging trap <niveau>` | Messages envoyés à un serveur syslog (lab 03) |

## À retenir

Les niveaux **plus bas en numéro sont plus graves**. Choisir `warnings` signifie « les avertissements et pire ». Pour un équipement de production, `informational` en mémoire et `warnings` sur la console est un bon équilibre.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `show logging` est vide | `logging buffered` est-il configuré, et les événements ont-ils été générés après ? |
| Pas d'heure dans les messages | `service timestamps log datetime` est-il présent ? |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Activer l'horodatage (`service timestamps log datetime msec localtime show-timezone`) et le tampon `logging buffered 16384 informational` sur R1.
- [ ] Filtrer l'affichage console avec `logging console warnings`, puis passer à `notifications`.
- [ ] Générer un événement sur `Loopback1` (`shutdown` / `no shutdown`) et lire les journaux via `show logging`.
- [ ] Expliquer le format `%FACILITÉ-NIVEAU-MNÉMONIQUE` et l'ordre de gravité des niveaux.
- [ ] Activer l'affichage en session distante avec `terminal monitor` et vider le tampon avec `clear logging`.

**Résultat attendu :** être capable de configurer la journalisation locale sur Cisco IOS et de filtrer les messages selon leur niveau de gravité.

**Suite : [lab 02](lab-02-intermediaire-ntp.md).**
