# Lab 02 — Capturer un ping avec Wireshark

<div align="center">
  <img src="https://img.shields.io/badge/LAB-02-2563EB?style=for-the-badge" alt="Lab 02">
  <img src="https://img.shields.io/badge/NIVEAU-JUNIOR-059669?style=for-the-badge" alt="Niveau junior">
  <img src="https://img.shields.io/badge/PROTOCOLES-ARP%20%26%20ICMP-7C3AED?style=for-the-badge" alt="Protocoles ARP et ICMP">
</div>

**Niveau : Junior**

## Objectif

Voir avec Wireshark ce qui passe réellement sur le câble quand un PC en pingue un autre : d'abord ARP, puis ICMP.

## Topologie

Celle du [lab 01](lab-01-junior-premier-ping.md).

```text
PC-A ──(Gi0/1)── SW1 ──(Gi0/2)── PC-B
```

| Équipement | Adresse |
|---|---|
| PC-A | `192.0.2.10/24` |
| PC-B | `192.0.2.11/24` |

## Prérequis

[Lab 01](lab-01-junior-premier-ping.md), Wireshark installé sur ta machine.

## Configuration

Recopie la configuration du lab 01 (SW1, PC-A, PC-B).

## Manipulation

1. Dans GNS3, clic droit sur le lien entre PC-A et SW1, puis **Start capture**. Wireshark s'ouvre.
2. Dans Wireshark, mets le filtre d'affichage : `arp || icmp`.
3. Sur PC-A : `clear arp` puis `ping 192.0.2.11 -c 2`.

## Ce que tu dois voir

| Ordre | Protocole | Contenu |
|---|---|---|
| 1 | ARP | Requête : « Who has 192.0.2.11? Tell 192.0.2.10 », envoyée en broadcast (`ff:ff:ff:ff:ff:ff`) |
| 2 | ARP | Réponse : « 192.0.2.11 is at » suivi de l'adresse MAC de PC-B |
| 3 | ICMP | Echo (ping) request de `192.0.2.10` vers `192.0.2.11` |
| 4 | ICMP | Echo (ping) reply en retour |

Clique sur un paquet ICMP et ouvre les couches :

- **Ethernet II** : les MAC source et destination (celles de PC-A et PC-B).
- **Internet Protocol** : les IP source et destination, et le champ **TTL**, qui vaut 64 sur un VPCS.
- **Internet Control Message Protocol** : le type 8 pour la requête, 0 pour la réponse.

## Vérification

- Relance `ping 192.0.2.11 -c 2` sans `clear arp` : il n'y a plus de paquets ARP, car PC-A a déjà la réponse en mémoire.
- La MAC de PC-B vue dans la réponse ARP est la même que dans `show ip` sur PC-B.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Wireshark ne s'ouvre pas | Dans GNS3, Edit puis Preferences puis Capture : vérifie la commande de Wireshark. |
| Aucun paquet affiché | Retire le filtre, puis vérifie que le ping fonctionne sur la console de PC-A. |

**Suite : [lab 03](lab-03-junior-ping-passerelle.md).**
