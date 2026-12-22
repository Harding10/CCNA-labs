# Lab 02 — LLDP : la découverte standard

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-CDP-LLDP-7C3AED?style=for-the-badge" alt="Domaine cdp-lldp">
</div>

**Niveau : Junior**

## Objectif

Activer LLDP, lire ses voisins, et comprendre ses différences avec CDP : LLDP fonctionne avec du matériel d'autres marques.

## Scénario professionnel

Vous êtes technicien réseau dans une entreprise qui déploie progressivement des équipements de plusieurs constructeurs aux côtés de ses routeurs et commutateurs Cisco (R1, SW1 et SW2 sur `192.0.2.0/24`). Pour garantir une découverte de voisinage interopérable, l'équipe vous demande d'activer et d'évaluer le protocole standard LLDP sans dépendre de CDP.

Votre mission consiste à :

1. Activer LLDP sur R1, SW1 et SW2 puis désactiver CDP afin d'observer LLDP seul.
2. Consulter la table des voisins LLDP et analyser leurs capacités détaillées.
3. Vérifier les minuteurs globaux et les compteurs d'annonces LLDP sur SW1.
4. Désactiver la transmission et la réception LLDP sur `e0/1` de SW1 et constater la disparition de SW2.

## Topologie

Celle du [lab 01](lab-01-junior-cdp.md).

```text
R1 ──(f0/0)────(e0/0)── SW1 ──(e0/1)────(e0/0)── SW2
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` |
| SW1 | Vlan1 | `192.0.2.11/24` |
| SW2 | Vlan1 | `192.0.2.12/24` |

## Prérequis

[Lab 01](lab-01-junior-cdp.md). Reprends la configuration de base du lab 01 pour R1, SW1 et SW2.

## Configuration

LLDP est **désactivé** par défaut sur Cisco. Sur R1, SW1 et SW2 :

```text
configure terminal
lldp run
end
write memory
```

**Explication :**

- `lldp run` : active le protocole standard IEEE 802.1AB (LLDP) globalement sur l'équipement, car il est désactivé par défaut sur Cisco IOS.

Pour voir LLDP seul, coupe CDP sur les trois équipements :

```text
configure terminal
no cdp run
end
```

**Explication :**

- `no cdp run` : désactive globalement CDP afin de vérifier que la découverte de voisinage repose uniquement sur LLDP.

## Vérification

1. Sur SW1 : `show lldp neighbors`. Tu vois `R1` et `SW2`, avec les colonnes `Local Intf`, `Hold-time`, `Capability` (R pour routeur, B pour bridge) et `Port ID`.
2. Sur SW1 : `show lldp neighbors detail`. Pour chaque voisin : `System Name`, description du système, adresse de gestion si elle est annoncée, et les capacités.
3. Sur SW1 : `show lldp`. Les minuteurs globaux : envoi toutes les 30 secondes, durée de validité de 120 secondes.
4. Sur SW1 : `show lldp traffic`. Les compteurs d'annonces envoyées et reçues.
5. Contrôler par interface : sur `SW1 e0/1`, `no lldp transmit` puis `no lldp receive`. SW2 disparaît de la table de SW1 une fois le délai de validité écoulé.

### CDP et LLDP côte à côte

| | CDP | LLDP |
|---|---|---|
| Origine | Cisco | IEEE 802.1AB (standard) |
| Activé par défaut | Oui | Non |
| Période d'envoi par défaut | 60 s | 30 s |
| Interopérabilité | Cisco uniquement | Toutes marques |
| Commande de voisins | `show cdp neighbors` | `show lldp neighbors` |

## À retenir

Sur un réseau mixte (téléphones IP, matériel d'autres marques), c'est LLDP qui fait fonctionner la découverte. Sur un réseau 100 % Cisco, les deux peuvent coexister.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `show lldp neighbors` est vide | `lldp run` est-il présent des deux côtés ? Attends 30 secondes. |
| La commande `lldp run` est inconnue | Ton image ne gère pas LLDP : fais seulement le lab CDP. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Activer LLDP (`lldp run`) sur R1, SW1 et SW2 et désactiver CDP (`no cdp run`).
- [ ] Identifier `R1` et `SW2` ainsi que leurs capacités (`R` / `B`) et ports via `show lldp neighbors`.
- [ ] Consulter les informations détaillées d'un voisin avec `show lldp neighbors detail`.
- [ ] Vérifier les minuteurs (30 s / 120 s) et les compteurs avec `show lldp` et `show lldp traffic`.
- [ ] Désactiver l'envoi et la réception LLDP sur `SW1 e0/1` (`no lldp transmit`, `no lldp receive`) et constater la disparition de SW2.

**Résultat attendu :** être capable de déployer et d'exploiter LLDP dans un environnement potentiellement multi-constructeurs et de le comparer à CDP.

**Suite : [lab 03](lab-03-intermediaire-explorer-reseau-cdp.md).**
