# Lab 03 — ACL nommées et ordre des règles

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ACL-7C3AED?style=for-the-badge" alt="Domaine acl">
</div>

**Niveau : Intermédiaire**

## Objectif

Modifier une ACL existante sans la reconstruire : lire les numéros de séquence, insérer une règle à un endroit précis, en supprimer une, et voir pourquoi l'ordre des règles est décisif.

## Scénario professionnel

Vous êtes administrateur réseau en charge du filtrage sur le routeur R1, où l'ACL étendue `LAN-A-VERS-B` est déjà en production sur l'interface d'entrée `f0/0`.

L'équipe d'exploitation vous demande des ajustements ponctuels — notamment bloquer temporairement le trafic ICMP de PC-2 (`192.0.2.11`) — sans interrompre le filtrage existant ni recréer toute la liste. Vous profitez de cette intervention pour vérifier l'impact de l'ordre des règles sur la sécurité.

Votre mission consiste à :

1. Consulter les numéros de séquence de l'ACL `LAN-A-VERS-B` sur R1.
2. Insérer puis supprimer une règle ciblée en tête de liste et vérifier son effet sur PC-1 et PC-2.
3. Reproduire puis corriger une erreur d'ordonnancement avec une règle `permit` trop large placée avant le `deny`.
4. Renuméroter proprement les entrées de l'ACL avec `resequence`.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[Lab 02](lab-02-intermediaire-acl-etendue.md). Garde sa configuration complète, avec l'ACL `LAN-A-VERS-B` appliquée en `in` sur `f0/0` de R1.

## Manipulation

### 1. Lire les numéros de séquence

Sur R1 : `show access-lists LAN-A-VERS-B`. Chaque règle porte un numéro (`10`, `20`, …). IOS les attribue de dix en dix pour laisser de la place entre elles.

### 2. Insérer une règle en tête

On veut interdire le ping de PC-2 vers n'importe où, avant les autres règles :

```text
configure terminal
ip access-list extended LAN-A-VERS-B
 1 deny icmp host 192.0.2.11 any
end
```

**Explication :**

- `1 deny icmp host 192.0.2.11 any` : insère la règle en numéro de séquence `1` (avant les règles `10`, `20`, …) pour bloquer le trafic ICMP provenant de PC-2 avant qu'un `permit` plus large ne soit évalué.

1. `show access-lists LAN-A-VERS-B` : la règle `1` est en première position.
2. `PC-2> ping 198.51.100.10 -c 2` : **échec**.
3. `PC-1> ping 198.51.100.10 -c 2` : succès.

### 3. Supprimer une règle

```text
configure terminal
ip access-list extended LAN-A-VERS-B
 no 1
end
```

**Explication :**

- `no 1` : supprime uniquement l'entrée portant le numéro de séquence `1` sans effacer le reste de l'ACL.

PC-2 pingue de nouveau.

### 4. L'erreur d'ordre classique

On place par erreur un `permit` large **avant** le `deny` :

```text
configure terminal
ip access-list extended LAN-A-VERS-B
 1 permit ip any any
end
```

1. Sur R2 : `telnet 198.51.100.20` : la connexion **réussit**, alors que la règle `deny tcp ... eq 23` existe toujours.
2. `show access-lists LAN-A-VERS-B` : le compteur de `deny tcp` ne bouge plus. Le `permit ip any any` en tête a déjà accepté le paquet : la première règle qui correspond gagne, les suivantes ne sont jamais lues.
3. Corrige : `ip access-list extended LAN-A-VERS-B` puis `no 1`. Reteste le Telnet : il est de nouveau refusé.

### 5. Remettre de l'ordre

```text
configure terminal
ip access-list resequence LAN-A-VERS-B 10 10
end
```

**Explication :**

- `ip access-list resequence LAN-A-VERS-B 10 10` : renumérote toutes les règles de l'ACL en partant de `10` avec un pas de `10` pour faciliter les insertions futures.

`show access-lists` : les règles sont renumérotées 10, 20, 30…

## À retenir

- Pas besoin de supprimer et recréer une ACL : on édite par numéro de séquence.
- Règles **précises en haut**, règles **larges en bas**.
- Une ACL numérotée à l'ancienne (`access-list 101 ...`) se modifie moins facilement : préfère les ACL nommées.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `1 deny ...` est refusé | Es-tu bien dans `ip access-list extended LAN-A-VERS-B` ? |
| Le comportement ne change pas | Efface les ARP/connexions de test et réessaie ; vérifie `show access-lists`. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Afficher les numéros de séquence de `LAN-A-VERS-B` avec `show access-lists LAN-A-VERS-B`.
- [ ] Insérer une règle `1 deny icmp host 192.0.2.11 any` et vérifier que PC-2 est bloqué mais pas PC-1.
- [ ] Supprimer une règle précise avec `no 1` sans recréer l'ACL complète.
- [ ] Expliquer et corriger l'effet d'une règle `1 permit ip any any` placée avant un `deny`.
- [ ] Renuméroter l'ACL par pas de 10 avec `ip access-list resequence LAN-A-VERS-B 10 10`.

**Résultat attendu :** l'ACL nommée est modifiée dynamiquement par numéros de séquence et ordonnée des règles les plus précises aux plus larges.

**Suite : [lab 04](lab-04-intermediaire-sens-placement.md).**
