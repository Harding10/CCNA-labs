# Lab 02 — Découper un /24 en quatre /26

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV4-7C3AED?style=for-the-badge" alt="Domaine ipv4">
</div>

**Niveau : Junior**

## Objectif

Découper `192.0.2.0/24` en quatre sous-réseaux égaux, calculer leurs plages, puis les configurer sur un routeur et lire la table de routage.

## Scénario professionnel

Vous êtes technicien réseau junior chargé de segmenter la plage `192.0.2.0/24` attribuée à une nouvelle agence. La direction prévoit quatre services de taille identique pouvant accueillir chacun jusqu'à 62 hôtes, et vous devez maquetter ces quatre sous-réseaux sur le routeur `R1` à l'aide d'interfaces loopback avant le déploiement physique.

Votre mission consiste à :

1. Valider le découpage de `192.0.2.0/24` en quatre sous-réseaux `/26` (`255.255.255.192`).
2. Configurer `Loopback1` à `Loopback4` sur `R1` avec la première adresse utilisable de chaque bloc.
3. Inspecter `show ip interface brief` et `show ip route connected` pour vérifier les réseaux `C` et adresses locales `L`.
4. Tester la correspondance d'une adresse (`192.0.2.100`) et vérifier le comportement d'un ping vers une adresse libre (`192.0.2.150`) et vers `192.0.2.129`.

## Topologie

Un seul routeur. Chaque sous-réseau est représenté par une interface loopback.

```text
R1  (Loopback1 à Loopback4)
```

## Le plan

Un `/26` a 64 adresses : 62 utilisables, plus l'adresse du réseau et celle de diffusion.

| Sous-réseau | Réseau | Première adresse utilisable | Dernière adresse utilisable | Diffusion |
|---|---|---|---|---|
| 1 | `192.0.2.0/26` | `192.0.2.1` | `192.0.2.62` | `192.0.2.63` |
| 2 | `192.0.2.64/26` | `192.0.2.65` | `192.0.2.126` | `192.0.2.127` |
| 3 | `192.0.2.128/26` | `192.0.2.129` | `192.0.2.190` | `192.0.2.191` |
| 4 | `192.0.2.192/26` | `192.0.2.193` | `192.0.2.254` | `192.0.2.255` |

Le masque `/26` s'écrit `255.255.255.192`. Le « pas » entre deux réseaux est 64.

## Prérequis

[Lab 01](lab-01-junior-mauvais-masque.md).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface Loopback1
 description SOUS-RESEAU-1
 ip address 192.0.2.1 255.255.255.192
exit
interface Loopback2
 description SOUS-RESEAU-2
 ip address 192.0.2.65 255.255.255.192
exit
interface Loopback3
 description SOUS-RESEAU-3
 ip address 192.0.2.129 255.255.255.192
exit
interface Loopback4
 description SOUS-RESEAU-4
 ip address 192.0.2.193 255.255.255.192
end
write memory
```

## Vérification

1. `show ip interface brief` : quatre loopbacks `up up` avec leurs adresses.
2. `show ip route connected` : quatre lignes `C` (réseaux `192.0.2.0/26`, `.64/26`, `.128/26`, `.192/26`) et quatre lignes `L` (les adresses de R1, en `/32`).
3. `show ip route 192.0.2.100` : R1 explique que cette adresse appartient au réseau `192.0.2.64/26`, via `Loopback2`.
4. `ping 192.0.2.150` : **échec**. L'adresse est dans le sous-réseau 3, mais aucun équipement ne la porte. Elle est donc valide mais libre.
5. `ping 192.0.2.129` : succès, c'est l'adresse de R1 sur `Loopback3`.

## Exercice

Sans regarder le tableau, trouve le réseau et la diffusion de :

| Adresse | Réponse |
|---|---|
| `192.0.2.77/26` | Réseau `192.0.2.64`, diffusion `192.0.2.127` |
| `192.0.2.200/26` | Réseau `192.0.2.192`, diffusion `192.0.2.255` |
| `192.0.2.63/26` | C'est une adresse de diffusion : on ne l'attribue pas à un équipement |

**Méthode :** divise le dernier nombre par 64, garde la partie entière, remultiplie par 64 : tu obtiens le réseau.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Une ligne `C` manque | `show running-config interface Loopback2` : le masque est-il `255.255.255.192` ? |

**Suite : [lab 03](lab-03-intermediaire-vlsm.md).**
