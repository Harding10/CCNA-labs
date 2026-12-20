# Lab 03 — Dépanner ARP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ARP-7C3AED?style=for-the-badge" alt="Domaine arp">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 02, trois pannes liées à ARP sont introduites une par une. Pour chacune : observer le symptôme, trouver la cause avec les tables ARP et MAC, corriger. Les solutions sont à la fin.

## Topologie

Celle du [lab 02](lab-02-intermediaire-arp-passerelle.md).

## Prérequis

Le lab 02 est terminé et fonctionne : PC-A pingue PC-B. Applique **une panne à la fois**, puis remets l'état d'origine.

---

## Panne 1

Sur SW-A :

```text
configure terminal
interface GigabitEthernet0/1
 switchport access vlan 99
end
```

**Symptôme.** PC-A n'arrive plus à joindre sa passerelle. Sur R1, `ping 192.0.2.10` échoue.
**À trouver :** ce que `show ip arp` sur R1 affiche pour `192.0.2.10`, et la commande qui montre la cause sur le switch.

## Panne 2

Sur R1 :

```text
configure terminal
arp 198.51.100.10 0000.dead.beef arpa
end
```

**Symptôme.** PC-A n'arrive plus à joindre PC-B, alors que PC-B pingue sa passerelle sans problème.
**À trouver :** pourquoi R1 n'arrive plus à envoyer de trames à PC-B.

## Panne 3

Sur PC-A :

```text
PC-A> ip 192.0.2.10/1 192.0.2.1
```

**Symptôme.** Le ping de PC-A vers PC-B **fonctionne**, et pourtant la configuration est fausse.
**À trouver :** la ligne de `arp` sur PC-A qui trahit l'erreur, et le mécanisme de R1 qui masque la panne. Pour le prouver, désactive-le : sur R1, `interface GigabitEthernet0/0` puis `no ip proxy-arp`, et reteste.

---

## Solutions

### Panne 1

**Cause.** Le port de PC-A est dans le VLAN 99, R1 est dans le VLAN 1. Les deux ne partagent plus de domaine de diffusion : la requête ARP de R1 n'atteint jamais PC-A.
**Preuve.** Sur R1, `show ip arp` montre `192.0.2.10` en `Incomplete`. Sur SW-A, `show vlan brief` place `Gi0/1` dans le VLAN 99.
**Correction.**

```text
configure terminal
interface GigabitEthernet0/1
 switchport access vlan 1
exit
no vlan 99
end
```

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

### Panne 3

**Cause.** Avec le masque `/1`, PC-A croit que `198.51.100.10` est dans son propre réseau. Il envoie donc la demande ARP directement. R1 répond à sa place grâce au **proxy ARP**, activé par défaut sur un routeur Cisco, ce qui fait marcher le ping.
**Preuve.** `arp` sur PC-A montre `198.51.100.10` associé à la MAC de R1 (celle de `192.0.2.1`), pas à celle de PC-B. Après `no ip proxy-arp`, le ping échoue.
**Correction.** Remets le bon masque : `ip 192.0.2.10/24 192.0.2.1`, et sur R1 `ip proxy-arp` sur `GigabitEthernet0/0` si tu l'avais désactivé.

## Retour à l'état de départ

Vérifie que PC-A pingue PC-B et que `show ip arp` sur R1 ne contient que des entrées dynamiques.
