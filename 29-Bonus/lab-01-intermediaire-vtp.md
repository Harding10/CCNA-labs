# Lab 01 — VTP : propager les VLAN, et ses dangers

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

**Niveau : Intermédiaire**

## Objectif

Créer un VLAN **une seule fois** sur un switch pour qu'il apparaisse sur les autres grâce à VTP, puis comprendre pourquoi beaucoup d'entreprises désactivent cette fonction.

## Scénario professionnel

Vous êtes technicien réseau dans un campus où plusieurs commutateurs doivent partager la même base de VLAN (`BUREAU` 10 et `INVITES` 20). Avant de déployer VTP en production, votre responsable vous demande de tester la réplication entre SW1 et SW2 et d'évaluer le risque lié au numéro de révision lors de l'ajout d'un switch tiers.

Votre mission consiste à :

1. Configurer SW1 en serveur VTP et SW2 en client VTP dans le domaine `LAB` sur le lien trunk `e0/0`.
2. Créer les VLAN 10 et 20 sur SW1 et vérifier leur propagation automatique sur SW2.
3. Observer l'évolution du numéro de révision avec `show vtp status` et le refus de création sur SW2.
4. Basculer SW2 en mode `transparent` pour constater la réinitialisation de la révision et la protection de la base locale.

## Topologie

```text
SW1 (serveur VTP) ──(e0/0)────(e0/0)── SW2 (client VTP)
```

| Équipement | Rôle VTP |
|---|---|
| SW1 | Serveur : on y crée les VLAN |
| SW2 | Client : reçoit les VLAN, ne peut pas en créer |

## Prérequis

[Trunk, lab 01](../08-Trunk/lab-01-junior-trunk-802-1q.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
vtp domain LAB
vtp mode server
vtp password Lab-Vtp-2026
interface Ethernet0/0
 switchport trunk encapsulation dot1q
 switchport mode trunk
 no shutdown
end
write memory
```

### SW2

```text
enable
configure terminal
hostname SW2
vtp domain LAB
vtp mode client
vtp password Lab-Vtp-2026
interface Ethernet0/0
 switchport trunk encapsulation dot1q
 switchport mode trunk
 no shutdown
end
write memory
```

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

## Vérification

1. Sur SW2 : `show vlan brief`. Seuls les VLAN d'usine (1, 1002 à 1005).
2. Sur SW1, crée deux VLAN :

```text
configure terminal
vlan 10
 name BUREAU
vlan 20
 name INVITES
end
```

3. Sur SW2, quelques secondes plus tard : `show vlan brief`. Les VLAN **10 et 20 apparaissent** : ils ont été appris par VTP, sans aucune commande sur SW2.
4. Sur SW1 : `show vtp status`. `VTP Operating Mode: Server`, `Configuration Revision` (le numéro de version de la base). Sur SW2 : même révision, mode `Client`.
5. Sur SW2 : essaie de créer un VLAN : `vlan 30`. IOS refuse : un client ne peut pas modifier la base.

## Le danger : le numéro de révision

VTP garde le **numéro de révision le plus élevé** : un switch qui annonce une révision supérieure écrase la base de tous les autres, **même s'il est vide**.

1. Sur SW1, ajoute et retire un VLAN plusieurs fois (`vlan 40` puis `no vlan 40`) : la révision monte.
2. Imagine qu'on branche un switch neuf, ou récupéré d'un autre réseau, avec le même domaine et mot de passe et une révision plus haute, mais sans VLAN : tous les VLAN de l'entreprise disparaissent.
3. Pour le voir : sur SW2, passe en mode transparent : `vtp mode transparent`. SW2 garde ses VLAN et ne reçoit plus rien (révision remise à 0), mais il continue de transmettre les messages aux autres.

## Les trois modes

| Mode | Crée des VLAN | Reçoit | Transmet |
|---|---|---|---|
| Serveur | Oui | Oui | Oui |
| Client | Non | Oui | Oui |
| Transparent | Oui, **localement** | Non | Oui |
| Off | Oui, localement | Non | Non |

## À retenir

- VTP fait gagner du temps, mais un seul switch mal préparé peut effacer les VLAN du réseau. C'est la raison pour laquelle on le met souvent en `transparent` ou `off`.
- Avant de brancher un switch d'occasion, remets sa révision à zéro (passage en mode `transparent` puis retour au mode voulu).

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| SW2 ne reçoit rien | Domaine et mot de passe identiques ? Le lien est-il un trunk ? `show vtp status` des deux côtés. |
| `vtp mode client` ne laisse pas modifier | C'est normal. |
