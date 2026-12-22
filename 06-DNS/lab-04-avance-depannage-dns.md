# Lab 04 — Dépanner le DNS

<div align="center">
  <img src="https://img.shields.io/badge/LAB-04-2563EB?style=for-the-badge" alt="Lab 04">
  <img src="https://img.shields.io/badge/NIVEAU-AVANC%C3%89-DC2626?style=for-the-badge" alt="Niveau avancé">
  <img src="https://img.shields.io/badge/DOMAINE-DNS-7C3AED?style=for-the-badge" alt="Domaine dns">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 03, trois pannes différentes empêchent la résolution de noms. Dans chaque cas, le réseau fonctionne : seul le nom pose problème. Pour chacune : observer, trouver la cause, corriger. Solutions à la fin.

## Scénario professionnel

Vous êtes administrateur réseau sollicité pour trois incidents distincts sur le VLAN 10 (`192.0.2.0/24`) où `R1` assure les services DHCP et DNS pour `PC-1`, `PC-2` et `SRV`. Les utilisateurs confirment que les accès par adresse IP fonctionnent, mais signalent tour à tour un échec de résolution de `srv.lab.test`, une absence totale de résolution après renouvellement DHCP, et un nom `www.lab.test` qui ne répond pas.

Votre mission consiste à :

1. Isoler chaque incident et confirmer d'abord que la connectivité IP reste opérationnelle.
2. Vérifier le serveur DNS reçu par le client (`show ip`) ainsi que le service et la table `show hosts` sur `R1`.
3. Identifier précisément si la défaillance se situe côté service DNS, option DHCP ou enregistrement de nom.
4. Appliquer le correctif approprié et valider le retour de la résolution et des pings par nom.

## Topologie

Celle du [lab 03](lab-03-intermediaire-dhcp-dns.md) : R1, SW1, SW2, PC-1, PC-2, SRV.

## Prérequis

Le lab 03 fonctionne : `PC-1> ping srv.lab.test` répond. Applique **une panne à la fois**.

## Méthode

1. Le ping par **adresse IP** fonctionne-t-il ? Si oui, le problème n'est pas le réseau.
2. Quel DNS le PC utilise-t-il (`show ip`) ?
3. Ce DNS répond-il, et que contient sa table (`show hosts`) ?

---

## Panne 1

Sur R1 :

```text
configure terminal
no ip dns server
end
```

**Symptôme.** `PC-1> ping 192.0.2.10` répond, `PC-1> ping srv.lab.test` échoue.
**À trouver :** ce que R1 ne fait plus, et la ligne qui le prouve.

## Panne 2

Sur R1 :

```text
configure terminal
ip dns server
ip dhcp pool BUREAU
 dns-server 192.0.2.53
end
clear ip dhcp binding *
```

Sur PC-1 : `ip dhcp -x` puis `ip dhcp`.

**Symptôme.** PC-1 a une adresse et une passerelle correctes, mais aucun nom ne se résout.
**À trouver :** où se trouve l'erreur (sur le PC ou sur le serveur DHCP), et pourquoi le DNS de R1 n'est pas en cause.

## Panne 3

Sur R1 :

```text
configure terminal
no ip host www.lab.test 192.0.2.10
ip host www.lab.test 192.0.2.11
end
```

**Symptôme.** `ping srv.lab.test` répond, `ping www.lab.test` se résout mais ne répond pas.
**À trouver :** l'adresse affichée lors de la résolution de `www.lab.test`, comparée à celle de SRV.

---

## Solutions

### Panne 1

**Cause.** `ip dns server` est retiré : R1 ne répond plus aux requêtes DNS, même si les entrées `ip host` existent toujours.
**Preuve.** `show running-config | include ip dns` n'affiche plus `ip dns server`.
**Correction.**

```text
configure terminal
ip dns server
end
```

### Panne 2

**Cause.** Le pool DHCP annonce `192.0.2.53`, un serveur DNS qui n'existe pas. R1 est un bon serveur, mais les PC n'y vont pas.
**Preuve.** `show ip` sur PC-1 : la ligne DNS vaut `192.0.2.53`.
**Correction.**

```text
configure terminal
ip dhcp pool BUREAU
 dns-server 192.0.2.1
end
```

Sur PC-1 : `ip dhcp -x` puis `ip dhcp`. Un bail déjà obtenu garde l'ancien DNS tant qu'il n'est pas renouvelé.

### Panne 3

**Cause.** L'entrée de `www.lab.test` pointe vers `192.0.2.11`, une adresse sans machine. Le DNS fonctionne, mais il répond une mauvaise information.
**Preuve.** `show hosts` sur R1 : `www.lab.test` associé à `192.0.2.11`, alors que SRV est en `192.0.2.10`.
**Correction.**

```text
configure terminal
no ip host www.lab.test 192.0.2.11
ip host www.lab.test 192.0.2.10
end
```

## À retenir

Un nom peut échouer pour trois raisons : le serveur DNS ne répond pas, le client ne l'interroge pas au bon endroit, ou la réponse est fausse.
