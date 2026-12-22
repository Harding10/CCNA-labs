# Lab 03 — Dépanner ARP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ARP-7C3AED?style=for-the-badge" alt="Domaine arp">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 02, trois pannes liées à ARP sont introduites une par une. Pour chacune : observer le symptôme, trouver la cause avec les tables ARP et MAC, corriger. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes administrateur réseau support niveau 2 sur l'architecture reliant `192.0.2.0/24` et `198.51.100.0/24` via `R1`, `SW-1` et `SW-2`. Trois tickets sont escaladés : `PC-1` ne joint plus sa passerelle, les flux de `PC-1` vers `PC-2` échouent malgré une passerelle joignable, et un troisième poste présente un fonctionnement suspect qui semble pourtant réussir un ping.

Votre mission consiste à :

1. Analyser chaque incident indépendamment en vérifiant les tables ARP, la table MAC et les configurations concernées.
2. Identifier la cause exacte de chaque anomalie sans modifier inutilement le reste du réseau.
3. Appliquer le correctif adapté puis remettre l'environnement dans son état nominal.
4. Valider que `PC-1` joint `PC-2` et que la table ARP de `R1` ne contient que des entrées dynamiques.

## Topologie

Celle du [lab 02](lab-02-intermediaire-arp-passerelle.md).

## Prérequis

Le lab 02 est terminé et fonctionne : PC-1 pingue PC-2. Applique **une panne à la fois**, puis remets l'état d'origine.

---

## Panne 1

Sur SW-1 :

```text
configure terminal
interface Ethernet0/1
 switchport access vlan 99
end
```

**Symptôme.** PC-1 n'arrive plus à joindre sa passerelle. Sur R1, `ping 192.0.2.10` échoue.
**À trouver :** ce que `show ip arp` sur R1 affiche pour `192.0.2.10`, et la commande qui montre la cause sur le switch.

## Panne 2

Sur R1 :

```text
configure terminal
arp 198.51.100.10 0000.dead.beef arpa
end
```

**Symptôme.** PC-1 n'arrive plus à joindre PC-2, alors que PC-2 pingue sa passerelle sans problème.
**À trouver :** pourquoi R1 n'arrive plus à envoyer de trames à PC-2.

## Panne 3

Sur PC-1 :

```text
PC-1> ip 192.0.2.10/1 192.0.2.1
```

**Symptôme.** Le ping de PC-1 vers PC-2 **fonctionne**, et pourtant la configuration est fausse.
**À trouver :** la ligne de `arp` sur PC-1 qui trahit l'erreur, et le mécanisme de R1 qui masque la panne. Pour le prouver, désactive-le : sur R1, `interface FastEthernet0/0` puis `no ip proxy-arp`, et reteste.

---

## Solutions

### Panne 1

**Cause.** Le port de PC-1 est dans le VLAN 99, R1 est dans le VLAN 1. Les deux ne partagent plus de domaine de diffusion : la requête ARP de R1 n'atteint jamais PC-1.
**Preuve.** Sur R1, `show ip arp` montre `192.0.2.10` en `Incomplete`. Sur SW-1, `show vlan brief` place `e0/1` dans le VLAN 99.
**Correction.**

```text
configure terminal
interface Ethernet0/1
 switchport access vlan 1
exit
no vlan 99
end
```

**Explication :**

- `switchport access vlan 1` : replace le port de `PC-1` dans le même domaine de diffusion que `R1` (VLAN 1).
- `no vlan 99` : supprime le VLAN 99 créé par erreur pour revenir à l'état nominal.

### Panne 2

**Cause.** Une entrée ARP statique associe `198.51.100.10` à une MAC inexistante. R1 envoie ses trames vers cette fausse MAC, que personne ne reçoit.
**Preuve.** `show ip arp` sur R1 : l'entrée de `198.51.100.10` est de type `ARPA` avec la MAC `0000.dead.beef` et un âge `-` (une entrée statique n'expire jamais).
**Correction.**

```text
configure terminal
no arp 198.51.100.10 0000.dead.beef arpa
end
clear ip arp
```

**Explication :**

- `no arp 198.51.100.10 0000.dead.beef arpa` : supprime l'entrée ARP statique erronée sur `R1`.
- `clear ip arp` : force la réinitialisation du cache ARP dynamique afin que `R1` résolve de nouveau la vraie MAC de `PC-2`.

### Panne 3

**Cause.** Avec le masque `/1`, PC-1 croit que `198.51.100.10` est dans son propre réseau. Il envoie donc la demande ARP directement. R1 répond à sa place grâce au **proxy ARP**, activé par défaut sur un routeur Cisco, ce qui fait marcher le ping.
**Preuve.** `arp` sur PC-1 montre `198.51.100.10` associé à la MAC de R1 (celle de `192.0.2.1`), pas à celle de PC-2. Après `no ip proxy-arp`, le ping échoue.
**Correction.** Remets le bon masque : `ip 192.0.2.10/24 192.0.2.1`, et sur R1 `ip proxy-arp` sur `FastEthernet0/0` si tu l'avais désactivé.

## Retour à l'état de départ

Vérifie que PC-1 pingue PC-2 et que `show ip arp` sur R1 ne contient que des entrées dynamiques.

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Diagnostiquer une séparation de VLAN empêchant la résolution ARP (`Incomplete` dans `show ip arp` et `show vlan brief`).
- [ ] Repérer et supprimer une entrée ARP statique erronée (âge `-` dans `show ip arp`).
- [ ] Identifier un mauvais masque masqué par le mécanisme de **proxy ARP** sur `R1`.
- [ ] Tester l'impact de `no ip proxy-arp` sur `FastEthernet0/0` avant de rétablir la configuration d'origine.
- [ ] Vérifier que `PC-1` pingue `PC-2` et que `show ip arp` sur `R1` ne contient plus que des entrées dynamiques.

**Résultat attendu :** les trois anomalies ARP sont identifiées, expliquées et corrigées, et la communication nominale entre `PC-1` et `PC-2` est rétablie.
