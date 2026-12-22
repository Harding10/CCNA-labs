# Lab 05 — Dépanner les ACL

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ACL-7C3AED?style=for-the-badge" alt="Domaine acl">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 02, quatre pannes font qu'une ACL ne se comporte pas comme prévu : tantôt elle laisse passer ce qu'elle devrait bloquer, tantôt elle bloque tout. Pour chacune : observer, trouver, corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes administrateur réseau d'astreinte suite à une série de modifications réalisées sur l'ACL `LAN-A-VERS-B` du routeur R1 entre LAN A (`192.0.2.0/24`) et LAN B (`198.51.100.0/24`).

Plusieurs tickets d'incident sont remontés : dans certains cas, le trafic Telnet de R2 vers R3 (`198.51.100.20`) traverse toujours le routeur malgré la règle de refus ; dans un autre cas, tout le LAN A perd l'accès à la fois au serveur et à sa passerelle.

Votre mission consiste à :

1. Reproduire chaque incident isolément sur la maquette opérationnelle du lab 02.
2. Inspecter le placement de l'ACL, ses compteurs et la syntaxe de chaque règle.
3. Identifier la cause exacte de chaque dysfonctionnement et appliquer le correctif approprié.
4. Prouver le retour à la normale avant de passer à l'incident suivant.

## Topologie

La maquette commune du [README](README.md), avec la configuration du [lab 02](lab-02-intermediaire-acl-etendue.md) : l'ACL `LAN-A-VERS-B` en `in` sur `f0/0` de R1.

## Prérequis

Le lab 02 fonctionne : le Telnet de R2 vers R3 est refusé, les pings passent. Applique **une panne à la fois**, puis remets l'état d'origine.

## Méthode

1. `show ip interface <interface> | include access list` : l'ACL est-elle posée, où, dans quel sens ?
2. `show access-lists` : quels compteurs bougent pendant ton test ? Une règle à zéro qui devrait correspondre est un indice.
3. Relis la règle en cherchant : le protocole, la source, la destination, le port, le masque inversé.

---

## Panne 1

Sur R1 :

```text
configure terminal
interface FastEthernet0/0
 no ip access-group LAN-A-VERS-B in
 ip access-group LAN-A-VERS-B out
end
```

**Symptôme.** Le Telnet de R2 vers R3 **réussit**, alors que la règle de refus existe.
**À trouver :** ce que l'ACL filtre maintenant, et pourquoi elle ne voit pas le trafic de LAN A vers LAN B.

## Panne 2

Sur R1 :

```text
configure terminal
ip access-list extended LAN-A-VERS-B
 no deny tcp 192.0.2.0 0.0.0.255 host 198.51.100.20 eq 23
 deny tcp 192.0.2.0 255.255.255.0 host 198.51.100.20 eq 23
end
```

(Remets l'ACL appliquée en `in` si tu viens de la panne 1.)

**Symptôme.** Le Telnet de R2 passe, le compteur de la règle `deny` reste à zéro.
**À trouver :** ce que le masque `255.255.255.0` fait dans une ACL.

## Panne 3

Sur R1 :

```text
configure terminal
ip access-list extended LAN-A-VERS-B
 no permit ip any any
end
```

**Symptôme.** Plus rien ne passe depuis LAN A : ni le ping vers le serveur, ni le ping vers la passerelle de PC-1.
**À trouver :** quelle règle manque, et pourquoi même la passerelle ne répond plus.

## Panne 4

Sur R1 :

```text
configure terminal
ip access-list extended LAN-A-VERS-B
 no deny tcp 192.0.2.0 0.0.0.255 host 198.51.100.20 eq 23
 1 deny tcp 192.0.2.0 0.0.0.255 host 198.51.100.21 eq 23
end
```

**Symptôme.** Le Telnet de R2 vers R3 passe. La règle `deny` existe, avec un compteur à zéro.
**À trouver :** la différence entre la destination de la règle et l'adresse réelle de R3.

---

## Solutions

### Panne 1

**Cause.** L'ACL est posée en `out` sur `f0/0`, donc elle filtre le trafic qui **sort vers LAN A**, pas celui qui en vient. Le Telnet de R2 vers R3 entre par `f0/0` et n'est jamais lu.
**Preuve.** `show ip interface FastEthernet0/0 | include access list` : `Outgoing access list is LAN-A-VERS-B`.
**Correction.**

```text
configure terminal
interface FastEthernet0/0
 no ip access-group LAN-A-VERS-B out
 ip access-group LAN-A-VERS-B in
end
```

**Explication :**

- `no ip access-group LAN-A-VERS-B out` puis `ip access-group LAN-A-VERS-B in` : replace le filtrage sur le flux entrant depuis LAN A au lieu du flux sortant vers LAN A.

### Panne 2

**Cause.** Un masque inversé se lit à l'envers du masque de sous-réseau : `255.255.255.0` signifie « ignore les trois premiers octets, compare le dernier à 0 ». La règle ne correspond qu'à `x.x.x.0`, jamais à `192.0.2.2`.
**Preuve.** `show access-lists` : la règle `deny` a zéro correspondance. Le bon masque inversé est `0.0.0.255`.
**Correction.**

```text
configure terminal
ip access-list extended LAN-A-VERS-B
 no deny tcp 192.0.2.0 255.255.255.0 host 198.51.100.20 eq 23
 1 deny tcp 192.0.2.0 0.0.0.255 host 198.51.100.20 eq 23
end
```

**Explication :**

- `0.0.0.255` : masque inversé correct pour `/24` (vérifie les 3 premiers octets `192.0.2` et ignore le dernier), à insérer en séquence `1` avant `permit ip any any`.

### Panne 3

**Cause.** Sans `permit ip any any`, le refus implicite de fin d'ACL bloque tout ce qui n'est pas explicitement autorisé. L'ACL est lue **à l'arrivée sur `f0/0`**, y compris pour les paquets adressés à R1 lui-même : la passerelle ne répond donc plus non plus.
**Preuve.** `show access-lists LAN-A-VERS-B` : une seule règle `deny`. Les compteurs ne bougent pas pour le reste, qui tombe dans le refus implicite.
**Correction.**

```text
configure terminal
ip access-list extended LAN-A-VERS-B
 permit ip any any
end
```

**Explication :**

- `permit ip any any` : ajouté en fin de liste, il empêche le refus implicite de bloquer le reste du trafic (y compris vers la passerelle R1).

### Panne 4

**Cause.** La règle vise `198.51.100.21` alors que R3 est en `198.51.100.20`. Elle est syntaxiquement correcte et ne s'applique à rien.
**Preuve.** Compare l'adresse de la règle avec `show ip interface brief` sur R3. Le compteur reste à zéro.
**Correction.**

```text
configure terminal
ip access-list extended LAN-A-VERS-B
 no 1
 1 deny tcp 192.0.2.0 0.0.0.255 host 198.51.100.20 eq 23
end
```

**Explication :**

- `host 198.51.100.20` : corrige l'IP cible vers celle réellement attribuée à R3 (`198.51.100.20` au lieu de `.21`).

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Contrôler le placement et le sens d'une ACL avec `show ip interface <interface> | include access list`.
- [ ] Interpréter les compteurs de `show access-lists` pour repérer une règle jamais atteinte.
- [ ] Diagnostiquer et corriger un mauvais sens d'application (`out` au lieu de `in` sur `FastEthernet0/0`).
- [ ] Corriger un masque de sous-réseau inversé erroné (`255.255.255.0` → `0.0.0.255`) et une adresse de destination inexacte.
- [ ] Rétablir le `permit ip any any` manquant pour lever un blocage total dû au refus implicite.

**Résultat attendu :** les quatre pannes sont diagnostiquées, corrigées et prouvées isolément, avec le filtrage Telnet rétabli et les pings fonctionnels.

## À retenir

Une ACL fautive donne trois symptômes : elle ne filtre rien (mauvais sens, mauvais masque, mauvaise adresse), elle filtre tout (refus implicite), ou elle filtre au mauvais endroit. Les compteurs de `show access-lists` disent laquelle.
