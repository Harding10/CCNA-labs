# Lab 03 — Négociation du trunk (DTP)

<div align="center">
  <img src="https://img.shields.io/badge/LAB-03-2563EB?style=for-the-badge" alt="Lab 03">
  <img src="https://img.shields.io/badge/NIVEAU-INTERM%C3%89DIAIRE-D97706?style=for-the-badge" alt="Niveau intermédiaire">
  <img src="https://img.shields.io/badge/DOMAINE-TRUNKING-7C3AED?style=for-the-badge" alt="Domaine trunking">
</div>

**Niveau : Intermédiaire**

## Objectif

Comprendre comment deux ports négocient automatiquement un trunk avec DTP, tester les combinaisons de modes, puis figer le trunk proprement.

## Scénario professionnel

Vous êtes administrateur réseau chargé de standardiser les liens inter-switches sur SW1 et SW2. Certains ports négocient encore dynamiquement via DTP, ce qui nuit à la prévisibilité et à la sécurité. Vous devez tester les combinaisons DTP sur `e0/0`, puis figer proprement le trunk.

Votre mission consiste à :

1. Configurer SW1 en `dynamic desirable` et SW2 en `dynamic auto` sur `e0/0`.
2. Tester chaque combinaison de modes (`auto`, `desirable`, `trunk`, `access`).
3. Relever le mode opérationnel et la négociation avec `show interfaces Ethernet0/0 switchport`.
4. Figer `e0/0` en mode `trunk` avec `switchport nonegotiate` sur les deux switches.

## Topologie

Deux switches reliés par `e0/0`. Pas de PC nécessaire : on lit l'état du port.

```text
SW1 ──(e0/0)────(e0/0)── SW2
```

## Prérequis

[Lab 02](lab-02-intermediaire-vlan-autorises-natif.md).

## Configuration de départ

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
vlan 20
 name INVITES
exit
interface Ethernet0/0
 switchport trunk encapsulation dot1q
 switchport mode dynamic desirable
 no shutdown
end
```

**Explication :**

- `switchport mode dynamic desirable` : demande activement la négociation DTP pour monter un trunk sur `Ethernet0/0`.

### SW2

```text
enable
configure terminal
hostname SW2
vlan 10
 name BUREAU
vlan 20
 name INVITES
exit
interface Ethernet0/0
 switchport trunk encapsulation dot1q
 switchport mode dynamic auto
 no shutdown
end
```

**Explication :**

- `switchport mode dynamic auto` : attend une proposition DTP du voisin pour passer en trunk (reste en `access` face à un autre `auto`).

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

## Les modes

| Mode | Comportement |
|---|---|
| `access` | Jamais de trunk |
| `trunk` | Toujours en trunk, et envoie des trames DTP |
| `dynamic auto` | Devient trunk si l'autre côté le propose |
| `dynamic desirable` | Propose le trunk et devient trunk si l'autre accepte |
| `trunk` + `nonegotiate` | Trunk fixe, sans aucun message DTP |

## Vérification

Après chaque changement, attends quelques secondes, puis lis sur SW1 et SW2 :

```text
show interfaces Ethernet0/0 switchport
```

Relève `Administrative Mode`, `Operational Mode` et `Negotiation of Trunking`.

### Tableau à remplir

| SW1 | SW2 | Résultat attendu |
|---|---|---|
| `dynamic desirable` | `dynamic auto` | Trunk |
| `dynamic auto` | `dynamic auto` | **Pas de trunk** (access) : personne ne propose |
| `dynamic desirable` | `dynamic desirable` | Trunk |
| `trunk` | `dynamic auto` | Trunk |
| `trunk` | `access` | **Pas de trunk** : les deux extrémités ne sont pas d'accord |

Pour changer un mode : `interface Ethernet0/0` puis `switchport mode <mode>`.

### Figer le trunk

La bonne pratique est de ne pas laisser un port négocier. Sur SW1 **et** SW2 :

```text
configure terminal
interface Ethernet0/0
 switchport mode trunk
 switchport nonegotiate
end
```

**Explication :**

- `switchport mode trunk` : force statiquement le port en trunk sans attendre DTP.
- `switchport nonegotiate` : désactive l'envoi de trames DTP (`Negotiation of Trunking: Off`).

`show interfaces Ethernet0/0 switchport` affiche alors `Negotiation of Trunking: Off`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le port reste `access` | Les deux côtés sont-ils en `auto` ? Au moins un doit être `desirable` ou `trunk`. |
| `nonegotiate` est refusé | Le port doit être en mode `trunk` ou `access` d'abord, pas `dynamic`. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Tester les cinq combinaisons de modes DTP (`desirable`, `auto`, `trunk`, `access`) entre SW1 et SW2.
- [ ] Relever `Administrative Mode`, `Operational Mode` et `Negotiation of Trunking` avec `show interfaces Ethernet0/0 switchport`.
- [ ] Expliquer pourquoi `dynamic auto` face à `dynamic auto` et `trunk` face à `access` ne forment pas de trunk.
- [ ] Figer `Ethernet0/0` en mode `trunk` avec `switchport nonegotiate` sur les deux switches.

**Résultat attendu :** la liaison `Ethernet0/0` fonctionne en trunk statique sans aucune négociation DTP active.

**Suite : [lab 04](lab-04-avance-depannage-trunk.md).**
