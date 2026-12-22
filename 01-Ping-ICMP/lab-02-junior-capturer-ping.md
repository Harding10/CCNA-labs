# Lab 02 — Capturer un ping avec Wireshark

<div align="center">
  <img src="https://img.shields.io/badge/LAB-02-2563EB?style=for-the-badge" alt="Lab 02">
  <img src="https://img.shields.io/badge/NIVEAU-JUNIOR-059669?style=for-the-badge" alt="Niveau junior">
  <img src="https://img.shields.io/badge/PROTOCOLES-ARP%20%26%20ICMP-7C3AED?style=for-the-badge" alt="Protocoles ARP et ICMP">
</div>

**Niveau : Junior**

## Objectif

Voir avec Wireshark ce qui passe réellement sur le câble quand un PC en pingue un autre : d'abord ARP, puis ICMP.

## Scénario professionnel

Vous êtes technicien réseau au support niveau 1. Votre responsable vous demande de documenter précisément les échanges produits sur le câble lorsqu'un poste (`PC-1`, `192.0.2.10/24`) contacte un voisin (`PC-2`, `192.0.2.11/24`) via `SW1`, afin d'aider les nouveaux techniciens à lire une capture réseau.

Votre mission consiste à :

1. Démarrer une capture Wireshark sur la liaison entre `PC-1` et `SW1` et appliquer le filtre `arp || icmp`.
2. Vider le cache ARP de `PC-1`, puis lancer un ping vers `PC-2`.
3. Identifier la requête et la réponse ARP ainsi que les quatre allers-retours ICMP et leur TTL.
4. Relancer le ping sans vider le cache pour constater l'absence de nouvelle résolution ARP.

## Topologie

Celle du [lab 01](lab-01-junior-premier-ping.md).

```text
PC-1 ──(e0/1)── SW1 ──(e0/2)── PC-2
```

| Équipement | Adresse |
|---|---|
| PC-1 | `192.0.2.10/24` |
| PC-2 | `192.0.2.11/24` |

## Prérequis

[Lab 01](lab-01-junior-premier-ping.md), Wireshark installé sur ta machine.

## Configuration

Recopie la configuration du lab 01 (SW1, PC-1, PC-2).

## Manipulation

1. Dans GNS3, clic droit sur le lien entre PC-1 et SW1, puis **Start capture**. Wireshark s'ouvre.
2. Dans Wireshark, mets le filtre d'affichage : `arp || icmp`.
3. Sur PC-1 : `clear arp` puis `ping 192.0.2.11 -c 4`.

## Ce que tu dois voir

![Capture Wireshark des échanges ARP et ICMP, avec une trame STP au paquet 14.](../image/01-Ping-ICMP/lab-02-junior-capturer-ping/image.png)

Le paquet 14 visible sur cette capture est une trame STP, indépendante du ping. Le filtre `arp || icmp` la masque lorsqu'il est appliqué.

### 1. Résolution ARP (paquets 8 et 9)

Avant le premier ping, PC-1 (`192.0.2.10`) connaît l'adresse IP de destination, mais pas encore son adresse MAC.

- **Paquet 8 (`ARP Request`)** : `Private_66:68:00` envoie une requête en broadcast à tout le réseau : « Qui a `192.0.2.11` ? Dites-le à `192.0.2.10`. »
- **Paquet 9 (`ARP Reply`)** : `192.0.2.11` répond directement en unicast à `Private_66:68:00` : « `192.0.2.11` est à l'adresse MAC `00:50:79:66:68:01`. »

### 2. Les 4 pings ICMP (paquets 10–13 et 15–18)

Une fois l'adresse MAC apprise, le trafic ICMP commence. Tu vois **4 allers-retours**, espacés d'environ une seconde chacun :

- **Paquets 10 et 11** : `seq=1` — `Echo request`, puis `Echo reply`.
- **Paquets 12 et 13** : `seq=2`.
- **Paquets 15 et 16** : `seq=3`.
- **Paquets 17 et 18** : `seq=4`.

Dans les détails IP, `ttl=64` indique qu'aucun routeur n'a décrémenté le TTL. La taille de `98` octets correspond à la trame capturée.

Les numéros de paquets peuvent varier selon les autres trames capturées. Repère aussi les paquets par leur protocole, leurs adresses et leur numéro de séquence (`seq`).

## Vérification

- Relance `ping 192.0.2.11 -c 4` sans `clear arp` : il n'y a plus de paquets ARP, car PC-1 a déjà la réponse en mémoire.
- La MAC de PC-2 vue dans la réponse ARP est la même que dans `show ip` sur PC-2.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Wireshark ne s'ouvre pas | Dans GNS3, Edit puis Preferences puis Capture : vérifie la commande de Wireshark. |
| Aucun paquet affiché | Retire le filtre, puis vérifie que le ping fonctionne sur la console de PC-1. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Lancer une capture Wireshark sur la liaison `PC-1`–`SW1` avec le filtre `arp || icmp`.
- [ ] Vider le cache ARP de `PC-1` (`clear arp`) avant de lancer `ping 192.0.2.11 -c 4`.
- [ ] Distinguer l'`ARP Request` en broadcast et l'`ARP Reply` en unicast dans la capture.
- [ ] Repérer les quatre paires `Echo request` / `Echo reply` et expliquer pourquoi `ttl=64`.
- [ ] Relancer le ping sans `clear arp` pour vérifier qu'aucune nouvelle résolution ARP n'a lieu.

**Résultat attendu :** vous savez lire une capture Wireshark d'un ping local et distinguer la phase ARP des échanges ICMP.

**Suite : [lab 03](lab-03-junior-ping-passerelle.md).**
