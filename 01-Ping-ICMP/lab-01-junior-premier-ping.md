# Lab 01 — Premier ping sur un réseau local

<div align="center">
  <img src="https://img.shields.io/badge/LAB-01-2563EB?style=for-the-badge" alt="Lab 01">
  <img src="https://img.shields.io/badge/NIVEAU-JUNIOR-059669?style=for-the-badge" alt="Niveau junior">
  <img src="https://img.shields.io/badge/R%C3%89SEAU-LAN-7C3AED?style=for-the-badge" alt="Réseau local">
</div>


**Niveau : Junior**

## Objectif

Configurer deux PC et un switch dans le même réseau, vérifier qu'ils se joignent, et voir comment le switch apprend leurs adresses MAC.

## Scénario professionnel

Vous êtes technicien réseau junior chargé de mettre en service deux nouveaux postes de travail (`PC-1` et `PC-2`) dans un bureau raccordé au commutateur `SW1`. Avant de remettre ces postes aux utilisateurs, vous devez préparer les ports d'accès sur le switch et valider la communication locale dans le réseau `192.0.2.0/24`.

Votre mission consiste à :

1. Configurer les ports d'accès `Ethernet0/1` et `Ethernet0/2` sur `SW1` ainsi que les adresses IP de `PC-1` et `PC-2`.
2. Vérifier la connectivité ICMP entre les deux postes et tester une adresse inexistante (`192.0.2.99`).
3. Contrôler la table ARP de `PC-1` pour confirmer la résolution d'adresse.
4. Consulter la table MAC dynamique de `SW1` afin de vérifier l'apprentissage des ports.

## Topologie

![alt text](../image/01-Ping-ICMP/lab-01-junior-premier-ping/image.png)


| Équipement | Interface | Adresse |
|---|---|---|
| PC-1 | e0 | `192.0.2.10/24` |
| PC-2 | e0 | `192.0.2.11/24` |

Pas de routeur : les deux PC sont dans le même réseau, donc pas de passerelle.

## Prérequis

Aucun.

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range Ethernet0/1 - 2
 description PC
 switchport mode access
 spanning-tree portfast
 no shutdown
end
write memory
```

### PC-1

```text
PC-1> ip 192.0.2.10/24
PC-1> save
```

### PC-2

```text
PC-2> ip 192.0.2.11/24
PC-2> save
```

## Vérification

1. Sur PC-1 : `ping 192.0.2.11 -c 4`. Quatre réponses. Le premier paquet peut être perdu ou plus lent : le PC doit d'abord demander l'adresse MAC de PC-2 (ARP).
2. Sur PC-1 : `arp`. Une ligne associe `192.0.2.11` à l'adresse MAC de PC-2.
3. Sur SW1 : `show mac address-table dynamic`. Deux lignes, une par PC, avec le port où chaque MAC a été apprise (`e0/1`, `e0/2`).
4. Sur PC-1 : `ping 192.0.2.99 -c 2`. Pas de réponse : personne n'a cette adresse.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Aucune réponse au début | Attends 30 s (le switch démarre ses ports), puis relance le ping. |
| Aucune réponse du tout | `show ip` sur chaque PC : les deux adresses sont-elles bien en `192.0.2.x/24` ? |
| La table MAC est vide | Fais d'abord un ping : le switch apprend les MAC en voyant passer les trames. |

**Suite : [lab 02](lab-02-junior-capturer-ping.md).**
