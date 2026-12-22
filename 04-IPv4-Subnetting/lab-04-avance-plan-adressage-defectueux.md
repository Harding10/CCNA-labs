# Lab 04 — Corriger un plan d'adressage défectueux

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV4-7C3AED?style=for-the-badge" alt="Domaine ipv4">
</div>

**Niveau : Avancé**

## Objectif

Une configuration contient six erreurs d'adressage. Tu la colles sur R1, tu lis ce que IOS accepte ou refuse, tu expliques chaque ligne avec un calcul de sous-réseau, puis tu corriges. Aucune explication n'est donnée avant que tu aies essayé : les solutions sont à la fin.

## Scénario professionnel

Vous êtes administrateur réseau chargé de reprendre le déploiement d'un routeur `R1` dont la préparation initiale a été réalisée dans l'urgence sur le bloc `192.0.2.0/24` (découpé en quatre `/26`). Plusieurs interfaces `Loopback1` à `Loopback5` sont restées sans adresse valide et le ticket signale des rejets d'IOS lors de l'application de la configuration.

Votre mission consiste à :

1. Appliquer la configuration reçue sur `R1` et relever précisément chaque message de refus d'IOS.
2. Identifier via `show ip interface brief` quelles interfaces sont affectées ou `unassigned`.
3. Justifier chaque anomalie par un calcul de sous-réseau (adresse réseau, plage utilisable, diffusion, chevauchement).
4. Corriger l'ensemble du plan afin d'obtenir cinq réseaux distincts et opérationnels dans `show ip route connected`.

## Topologie

Un seul routeur, des interfaces loopback.

```text
R1  (Loopback1 à Loopback5)
```

## Prérequis

[Lab 02](lab-02-junior-decouper-en-26.md) et [lab 03](lab-03-intermediaire-vlsm.md).

## Le plan voulu

Le réseau `192.0.2.0/24` est découpé en quatre `/26` :

| Bloc | Réseau | Plage utilisable |
|---|---|---|
| 1 | `192.0.2.0/26` | `.1` à `.62` |
| 2 | `192.0.2.64/26` | `.65` à `.126` |
| 3 | `192.0.2.128/26` | `.129` à `.190` |
| 4 | `192.0.2.192/26` | `.193` à `.254` |

Chaque loopback doit avoir une adresse dans un bloc **différent**.

## Configuration défectueuse

```text
enable
configure terminal
hostname R1
interface Loopback1
 ip address 192.0.2.64 255.255.255.192
exit
interface Loopback2
 ip address 192.0.2.63 255.255.255.192
exit
interface Loopback3
 ip address 192.0.2.130 255.255.255.192
exit
interface Loopback4
 ip address 192.0.2.140 255.255.255.224
exit
interface Loopback5
 ip address 192.0.2.200 255.255.255.0
end
```

## À faire

1. Colle la configuration. Note chaque message d'erreur affiché.
2. `show ip interface brief` : quelles loopbacks ont reçu une adresse, lesquelles sont `unassigned` ?
3. Pour chaque ligne refusée, écris la raison avec un calcul (réseau, plage, diffusion).
4. Corrige jusqu'à ce que les cinq loopbacks aient une adresse valide, sans chevauchement.
5. `show ip route connected` : tu dois obtenir cinq réseaux directement connectés.

---

## Solutions

| Interface | Adresse tapée | Résultat | Raison | Correction |
|---|---|---|---|---|
| Loopback1 | `192.0.2.64/26` | Refusée (message `Bad mask`) | C'est l'adresse du **réseau** du bloc 2, pas une adresse d'équipement | `192.0.2.65/26` |
| Loopback2 | `192.0.2.63/26` | Refusée (`Bad mask`) | C'est l'adresse de **diffusion** du bloc 1 (`.0` à `.63`) | `192.0.2.62/26` |
| Loopback3 | `192.0.2.130/26` | Acceptée | `.130` est dans le bloc 3 (`.128` à `.191`) | Rien |
| Loopback4 | `192.0.2.140/27` | Refusée (`overlaps with Loopback3`) | Le réseau `192.0.2.128/27` est contenu dans le bloc 3, déjà pris par Loopback3 | `192.0.2.193/26` (bloc 4, libre) |
| Loopback5 | `192.0.2.200/24` | Refusée (`overlaps`) | Un `/24` englobe les quatre blocs : il chevauche tout le reste | Il n'y a plus de bloc libre : utilise un autre réseau, par exemple `198.51.100.1/26` |

Les messages exacts varient un peu selon la version d'IOS ; l'important est de reconnaître les deux familles : adresse interdite (`Bad mask`) et chevauchement (`overlaps`).

### Configuration corrigée

```text
configure terminal
interface Loopback1
 ip address 192.0.2.65 255.255.255.192
exit
interface Loopback2
 ip address 192.0.2.62 255.255.255.192
exit
interface Loopback4
 ip address 192.0.2.193 255.255.255.192
exit
interface Loopback5
 ip address 198.51.100.1 255.255.255.192
end
```

### Preuve

`show ip route connected` affiche : `192.0.2.0/26` (Loopback2), `192.0.2.64/26` (Loopback1), `192.0.2.128/26` (Loopback3), `192.0.2.192/26` (Loopback4) et `198.51.100.0/26` (Loopback5).

## À retenir

Avant d'attribuer une adresse, vérifie trois choses : elle n'est ni l'adresse du réseau ni celle de diffusion, elle est dans le bloc prévu, et son bloc n'est pas déjà pris sur le même équipement.
