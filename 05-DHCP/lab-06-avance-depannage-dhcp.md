# Lab 06 — Dépanner un réseau DHCP

<div align="center">
  <img src="https://img.shields.io/badge/LAB-06-2563EB?style=for-the-badge" alt="Lab 06">
  <img src="https://img.shields.io/badge/NIVEAU-AVANC%C3%89-DC2626?style=for-the-badge" alt="Niveau avancé">
  <img src="https://img.shields.io/badge/DOMAINE-DHCP-7C3AED?style=for-the-badge" alt="Domaine dhcp">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 04, quatre pannes différentes sont introduites une par une. Pour chacune, tu observes le symptôme, tu trouves la cause avec des commandes `show`, tu corriges, puis tu le prouves. Les solutions sont à la fin : essaie d'abord seul.

## Scénario professionnel

Vous êtes administrateur réseau de garde sur l'infrastructure double VLAN (`VLAN 10 — BUREAU` et `VLAN 20 — INVITES`) desservie par `R1`, `SW1` et `SW2`. Quatre tickets d'incident successifs remontent du support : un seul poste invité ne reçoit plus d'adresse, l'ensemble du VLAN 20 est bloqué, le VLAN 10 semble ne plus avoir d'adresses libres, et des postes du VLAN 10 communiquent localement sans pouvoir joindre l'autre VLAN.

Votre mission consiste à :

1. Reproduire et analyser chaque panne isolément sans consulter les solutions.
2. Diagnostiquer la cause exacte à l'aide de `show interfaces trunk`, `show ip dhcp pool`, `show ip interface brief`, `show ip` et, si besoin, `debug ip dhcp server packet`.
3. Appliquer la correction adaptée et forcer le renouvellement DHCP sur les postes touchés.
4. Prouver le rétablissement complet avant de passer au ticket suivant.

## Topologie

Celle du [lab 04](lab-04-intermediaire-dhcp-deux-vlan.md) : R1, SW1, SW2, PC-1 et PC-2 en VLAN 10, PC-3 et PC-4 en VLAN 20.

## Prérequis

Le lab 04 est terminé et fonctionne : les quatre PC ont un bail, PC-1 pingue PC-4. Si tu n'as plus la maquette, recopie sa configuration.

## Règle du jeu

- Applique **une seule panne à la fois**.
- Sur les PC, `ip dhcp -x` puis `ip dhcp` force une nouvelle demande.
- Après chaque panne, remets la configuration d'origine (la solution la rappelle) et vérifie que tout refonctionne avant de passer à la suivante.

---

## Panne 1 — Un seul PC n'a plus d'adresse

Sur SW2 :

```text
configure terminal
interface Ethernet0/0
 switchport trunk allowed vlan remove 20
end
```

Sur PC-4 : `ip dhcp -x` puis `ip dhcp`.

**Symptôme.** PC-4 n'obtient pas d'adresse. PC-3, PC-1 et PC-2 n'ont aucun problème.
**À trouver :** pourquoi seul PC-4 est touché, et la commande qui le montre.

## Panne 2 — Tout le VLAN 20 n'a plus d'adresse

Sur R1 :

```text
configure terminal
no ip dhcp pool INVITES
ip dhcp pool INVITES
 network 198.51.101.0 255.255.255.0
 default-router 198.51.100.1
 lease 0 1
end
```

Sur PC-3 et PC-4 : `ip dhcp -x` puis `ip dhcp`.

**Symptôme.** Plus aucun PC du VLAN 20 n'obtient d'adresse. Le VLAN 10 fonctionne.
**À trouver :** la cause côté R1, avec `show ip dhcp pool` et `show ip interface brief`. Pour voir le message de R1, utilise `debug ip dhcp server packet` pendant que PC-3 redemande, puis `undebug all`.

## Panne 3 — Le VLAN 10 n'a plus d'adresse libre

Sur R1 :

```text
clear ip dhcp binding *
configure terminal
ip dhcp excluded-address 192.0.2.100 192.0.2.149
end
```

Sur PC-1 et PC-2 : `ip dhcp -x` puis `ip dhcp`.

**Symptôme.** PC-1 et PC-2 n'obtiennent plus d'adresse, alors que le serveur répond bien.
**À trouver :** ce que `show ip dhcp pool` dit de ce pool, et la ligne de configuration responsable.

## Panne 4 — Les PC ont une adresse mais n'atteignent pas l'autre VLAN

Sur R1 :

```text
configure terminal
ip dhcp pool BUREAU
 default-router 192.0.2.254
end
```

Sur PC-1 et PC-2 : `ip dhcp -x` puis `ip dhcp`.

**Symptôme.** PC-1 et PC-2 ont une adresse. PC-1 pingue PC-2, mais `ping 192.0.2.1` et `ping 198.51.100.100` échouent.
**À trouver :** la valeur de passerelle reçue (`show ip` sur PC-1) comparée à l'adresse réelle de R1 (`show ip interface brief`).

---

## Solutions

### Panne 1

**Cause.** Le VLAN 20 n'est plus autorisé sur le trunk de SW2 vers SW1. Les demandes de PC-4 n'atteignent jamais R1. PC-3, sur SW1, ne dépend pas de ce trunk pour joindre R1.
**Preuve.** `show interfaces trunk` sur SW2 : le VLAN 20 ne figure plus dans la liste des VLAN autorisés.
**Correction.**

```text
configure terminal
interface Ethernet0/0
 switchport trunk allowed vlan add 20
end
```

Sur PC-4 : `ip dhcp -x` puis `ip dhcp`. Il reçoit une adresse en `198.51.100.x`.

### Panne 2

**Cause.** Le pool `INVITES` annonce le réseau `198.51.101.0/24`, alors que l'interface `f0/0.20` est en `198.51.100.1/24`. Aucun pool ne correspond au réseau qui reçoit la demande : R1 ne propose rien.
**Preuve.** `show ip dhcp pool` affiche le réseau `198.51.101.0`. Le debug mentionne l'absence de pool pour `198.51.100.1`.
**Correction.**

```text
configure terminal
no ip dhcp pool INVITES
ip dhcp pool INVITES
 network 198.51.100.0 255.255.255.0
 default-router 198.51.100.1
 lease 0 1
end
```

### Panne 3

**Cause.** La plage `192.0.2.100` à `192.0.2.149` a été exclue : toutes les adresses du pool sont retirées de la distribution. Il n'en reste aucune à proposer.
**Preuve.** `show ip dhcp pool` sur le pool `BUREAU` : zéro adresse louée et zéro adresse disponible. `show running-config | include excluded` montre la ligne.
**Correction.**

```text
configure terminal
no ip dhcp excluded-address 192.0.2.100 192.0.2.149
end
```

### Panne 4

**Cause.** Le pool annonce `192.0.2.254` comme passerelle, une adresse que personne n'utilise. Le DHCP fonctionne, mais l'option distribuée est fausse : tout ce qui sort du VLAN échoue.
**Preuve.** `show ip` sur PC-1 : passerelle `192.0.2.254`. `show ip interface brief` sur R1 : l'interface du VLAN 10 est en `192.0.2.1`.
**Correction.**

```text
configure terminal
ip dhcp pool BUREAU
 default-router 192.0.2.1
end
```

Sur PC-1 et PC-2 : `ip dhcp -x` puis `ip dhcp`. Les pings vers `192.0.2.1` et `198.51.100.100` répondent de nouveau.

## Remise à zéro

Vérifie que `show running-config | include excluded` ne contient que les quatre exclusions du lab 04, puis `clear ip dhcp binding *` sur R1 et `ip dhcp -x` sur les PC.
