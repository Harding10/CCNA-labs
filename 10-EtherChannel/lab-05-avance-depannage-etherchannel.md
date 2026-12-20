# Lab 05 — Dépanner un EtherChannel

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ETHERCHANNEL-7C3AED?style=for-the-badge" alt="Domaine etherchannel">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 02, trois pannes touchent l'EtherChannel. Pour chacune : observer, lire `show etherchannel summary`, trouver la cause, corriger. Les solutions sont à la fin.

## Topologie

Celle du [lab 02](lab-02-intermediaire-etherchannel-trunk.md) : SW1 et SW2 reliés par `Po1` (`Gi0/0` et `Gi0/1`), quatre PC sur les VLAN 10 et 20.

## Prérequis

Le lab 02 fonctionne : `Po1(SU)` avec deux ports `P`, les quatre PC se pinguent par VLAN. Applique **une panne à la fois**, puis remets l'état d'origine.

---

## Panne 1

Sur SW2 :

```text
configure terminal
interface range GigabitEthernet0/0 - 1
 no channel-group 1
 channel-group 1 mode on
end
```

**Symptôme.** Plus de canal formé. Les pings entre switches échouent ou deviennent instables.
**À trouver :** l'état des ports sur SW1 et SW2 dans `show etherchannel summary`, et pourquoi les deux côtés ne s'entendent pas.

## Panne 2

Sur SW2 :

```text
configure terminal
interface GigabitEthernet0/1
 switchport trunk allowed vlan 10
end
```

**Symptôme.** Un message `%EC-5-CANNOT_BUNDLE2` ou similaire apparaît sur la console, et un des deux ports quitte le canal.
**À trouver :** le drapeau du port dans `show etherchannel summary`, et la commande qui montre la différence entre ce port et `Po1`.

## Panne 3

Sur SW1 :

```text
configure terminal
interface GigabitEthernet0/1
 shutdown
end
```

**Symptôme.** Aucun. Les quatre PC continuent de se pinguer.
**À trouver :** comment savoir que le lien est dégradé alors que tout fonctionne, et ce qu'il adviendrait si le second câble tombait aussi.

---

## Solutions

### Panne 1

**Cause.** SW1 est en `active` (LACP) et SW2 en `on` (aucune négociation). Les deux côtés ne parlent pas le même langage : LACP n'obtient jamais de réponse, et SW2 force un canal que SW1 ne reconnaît pas.
**Preuve.** `show etherchannel summary` : sur SW1, les ports sont en `I` (autonomes) ; sur SW2, le canal est forcé.
**Correction.** Remets LACP des deux côtés :

```text
configure terminal
interface range GigabitEthernet0/0 - 1
 no channel-group 1
 channel-group 1 mode active
end
```

### Panne 2

**Cause.** `Gi0/1` de SW2 n'a plus les mêmes VLAN autorisés que le canal : les ports membres doivent avoir une configuration identique, sinon le port incompatible est suspendu.
**Preuve.** `show etherchannel summary` : `Gi0/1(s)`. `show running-config interface GigabitEthernet0/1` montre `allowed vlan 10` alors que `Po1` autorise `10,20`.
**Correction.**

```text
configure terminal
interface GigabitEthernet0/1
 no switchport trunk allowed vlan
end
```

Cette commande supprime la restriction du port, qui reprend alors la configuration de `Po1`. Si le port reste suspendu, fais `shutdown` puis `no shutdown`.

### Panne 3

**Cause.** Un câble est arrêté. L'autre porte tout le trafic : c'est exactement ce que l'EtherChannel doit permettre, mais le canal n'a plus de redondance.
**Preuve.** `show etherchannel summary` : `Gi0/1(D)` et `Po1(SU)` avec un seul port `P`.
**Correction.**

```text
configure terminal
interface GigabitEthernet0/1
 no shutdown
end
```

Si le second câble tombe aussi, `Po1` passe en `SD` et la liaison est coupée.

## À retenir

Un EtherChannel qui fonctionne n'est pas forcément sain : lis toujours `show etherchannel summary` et compte les ports en `P`.
