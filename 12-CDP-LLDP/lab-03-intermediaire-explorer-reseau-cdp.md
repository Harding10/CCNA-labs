# Lab 03 — Explorer un réseau inconnu avec CDP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-CDP-LLDP-7C3AED?style=for-the-badge" alt="Domaine cdp-lldp">
</div>

**Niveau : Intermédiaire**

## Objectif

Depuis la console d'un seul routeur, découvrir tout le réseau en suivant les voisins CDP de proche en proche : lire un voisin, s'y connecter, lire ses voisins, et ainsi de suite.

## Scénario professionnel

Vous êtes administrateur réseau et intervenez sur un segment d'infrastructure dont le plan de câblage a été égaré. Vous ne disposez d'un accès console direct que sur le routeur R1 (`192.0.2.1/24`), et devez cartographier l'ensemble des commutateurs et routeurs raccordés en aval jusqu'au bout de la chaîne sans quitter cette session.

Votre mission consiste à :

1. Identifier le premier voisin direct de R1 et relever son adresse IP de gestion via CDP.
2. Vous connecter de proche en proche en Telnet jusqu'au dernier équipement du réseau.
3. Recenser les voisins directs et les paires de ports interconnectés sur chaque équipement traversé.
4. Compléter le tableau de découverte et confirmer sa correspondance avec la topologie réelle.

## Topologie

```text
R1 ──(f0/0)────(e0/0)── SW1 ──(e0/1)────(e0/0)── SW2 ──(e0/1)────(f0/0)── R2 ──(g1/0)────(f0/0)── R3
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` |
| SW1 | Vlan1 | `192.0.2.11/24` |
| SW2 | Vlan1 | `192.0.2.12/24` |
| R2 | f0/0 | `192.0.2.2/24` |
| R2 | g1/0 | `10.0.23.1/30` |
| R3 | f0/0 | `10.0.23.2/30` |

Dans ce lab, tu ne regardes que la console de R1 une fois la maquette construite.

## Prérequis

[Lab 01](lab-01-junior-cdp.md). L'accès Telnet est utilisé ici seulement pour l'exercice : le dossier SSH-AAA montre comment le remplacer par SSH.

## Configuration

Sur **tous** les équipements, ajoute l'accès distant :

```text
configure terminal
enable secret Lab-Enable-2026
line vty 0 4
 password Lab-Vty-2026
 login
end
```

**Explication :**

- `enable secret Lab-Enable-2026` : définit un mot de passe chiffré pour accéder au mode privilégié à distance.
- `line vty 0 4` : ouvre le paramétrage des 5 premières sessions d'accès distant (Telnet/SSH).
- `password Lab-Vty-2026` et `login` : exigent le mot de passe VTY lors de la connexion Telnet.

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
```

### SW1

```text
enable
configure terminal
hostname SW1
interface range Ethernet0/0 - 1
 switchport mode access
 no shutdown
exit
interface Vlan1
 ip address 192.0.2.11 255.255.255.0
 no shutdown
end
```

### SW2

```text
enable
configure terminal
hostname SW2
interface range Ethernet0/0 - 1
 switchport mode access
 no shutdown
exit
interface Vlan1
 ip address 192.0.2.12 255.255.255.0
 no shutdown
end
```

### R2

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 ip address 192.0.2.2 255.255.255.0
 no shutdown
exit
interface GigabitEthernet1/0
 ip address 10.0.23.1 255.255.255.252
 no shutdown
end
```

### R3

```text
enable
configure terminal
hostname R3
interface FastEthernet0/0
 ip address 10.0.23.2 255.255.255.252
 no shutdown
end
```

Ajoute ensuite sur chacun la configuration d'accès distant ci-dessus, puis `write memory`.

## Exploration

À partir de la console de **R1 uniquement** :

1. `show cdp neighbors`. Tu vois `SW1`.
2. `show cdp neighbors detail`. Relève l'adresse IP de SW1 : `192.0.2.11`.
3. `telnet 192.0.2.11` (mot de passe `Lab-Vty-2026`, puis `enable`). Tu es sur SW1.
4. Sur SW1 : `show cdp neighbors detail`. Tu vois R1 et SW2 (`192.0.2.12`).
5. `telnet 192.0.2.12` : tu es sur SW2. `show cdp neighbors detail` : SW1 et R2 (`192.0.2.2`).
6. `telnet 192.0.2.2` : tu es sur R2. `show cdp neighbors detail` : SW2 et R3 (`10.0.23.2`).
7. `telnet 10.0.23.2` : tu es sur R3. `show cdp neighbors` : R2 seulement, c'est le bout du réseau.

Pour revenir d'un saut : `exit`. Pour suspendre une session sans la fermer : `Ctrl+Maj+6` puis `x`.

## Vérification

Complète ce tableau **uniquement avec ce que CDP t'a appris** :

| Équipement | Voisins | Ports utilisés |
|---|---|---|
| R1 | SW1 | `e0/0` ↔ `SW1 e0/0` |
| SW1 | R1, SW2 | |
| SW2 | SW1, R2 | |
| R2 | SW2, R3 | |
| R3 | R2 | |

Compare avec la topologie réelle : elle doit correspondre.

## À retenir

CDP ne montre que les voisins directs ; en suivant les adresses de gestion, on reconstruit tout un réseau depuis une seule console. C'est aussi pour cette raison qu'on désactive CDP sur les liens vers l'extérieur.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `telnet` ne répond pas | L'équipement visé a-t-il une IP (`show ip interface brief`) et `line vty 0 4` avec un mot de passe ? |
| Un voisin n'a pas d'adresse dans `detail` | L'interface du voisin n'a pas d'IP : CDP n'a rien à annoncer. |

Remplace Telnet par SSH dès que tu as vu le dossier SSH-AAA.

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Configurer l'accès VTY (`enable secret`, `line vty 0 4`, `password`, `login`) sur les cinq équipements.
- [ ] Relever l'adresse IP de gestion de chaque voisin avec `show cdp neighbors detail` sans quitter la console de R1.
- [ ] Rebondir en Telnet de R1 vers SW1 (`192.0.2.11`), SW2 (`192.0.2.12`), R2 (`192.0.2.2`) puis R3 (`10.0.23.2`).
- [ ] Compléter le tableau des voisins et des paires de ports pour les cinq équipements et vérifier qu'il correspond à la topologie réelle.
- [ ] Naviguer entre les sessions ouvertes avec `exit` ou `Ctrl+Maj+6` puis `x`.

**Résultat attendu :** être capable de cartographier un réseau Cisco inconnu de proche en proche grâce à CDP depuis une seule console.
