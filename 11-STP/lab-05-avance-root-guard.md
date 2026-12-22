# Lab 05 — Root Guard : empêcher un switch intrus de devenir racine

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STP-7C3AED?style=for-the-badge" alt="Domaine stp">
</div>

**Niveau : Avancé**

## Objectif

Un switch branché par erreur (ou par malveillance) avec une priorité très basse peut devenir root bridge et détourner tout le trafic. Tu le provoques, puis tu l'empêches avec Root Guard.

## Scénario professionnel

Vous êtes ingénieur réseau sur le VLAN 10 (`BUREAU`), où SW1 est le root bridge légitime (priorité `4096`). Un switch tiers (SW4) doit être raccordé au port `e0/3` de SW2, avec un risque d'usurpation de racine s'il émet des BPDU prioritaires. Vous devez démontrer ce risque puis verrouiller la topologie avec Root Guard.

Votre mission consiste à :

1. Vérifier que SW1 est bien la racine initiale du VLAN 10 sur SW2.
2. Brancher SW4 (priorité `0`) sur `SW2 e0/3` et constater la prise de contrôle STP.
3. Activer `spanning-tree guard root` sur `SW2 e0/3` et vérifier `Root Inconsistent` (`BKN*`).
4. Retirer la priorité de SW4 pour observer le déblocage automatique et noter le rôle de Loop Guard.

## Topologie

```text
PC-1 ──(e0/2)── SW1 ──(e0/0)────(e0/0)── SW2 ──(e0/3)────(e0/0)── SW4 (intrus)
```

| Équipement | Rôle | Priorité VLAN 10 |
|---|---|---|
| SW1 | root bridge légitime | 4096 |
| SW2 | switch d'accès | par défaut (32768) |
| SW4 | intrus | 0 |

| Hôte | Adresse |
|---|---|
| PC-1 | `192.0.2.10/24` |

## Prérequis

[Lab 02](lab-02-intermediaire-root-bridge.md) et [lab 04](lab-04-intermediaire-portfast-bpdu-guard.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
exit
spanning-tree vlan 10 priority 4096
interface Ethernet0/0
 description TRUNK-VERS-SW2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
exit
interface Ethernet0/2
 description PC-1
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
end
write memory
```

### SW2

```text
enable
configure terminal
hostname SW2
vlan 10
 name BUREAU
exit
interface Ethernet0/0
 description TRUNK-VERS-SW1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
exit
interface Ethernet0/3
 description VERS-SW4
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
end
write memory
```

### SW4 (à brancher à l'étape 2)

```text
enable
configure terminal
hostname SW4
vlan 10
 name BUREAU
exit
spanning-tree vlan 10 priority 0
interface Ethernet0/0
 description VERS-SW2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
end
```

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

### PC

```text
PC-1> ip 192.0.2.10/24
```

## Manipulation

### Étape 1 — État normal

Sur SW2 : `show spanning-tree vlan 10`. Le root est SW1 (`Root ID` avec priorité `4106`).

### Étape 2 — L'intrus devient racine

Branche SW4 sur `SW2 e0/3`. Attends la convergence, puis `show spanning-tree vlan 10` sur SW1 et SW2 : le root est maintenant SW4 (priorité `10`). Le trafic de SW1 vers SW2 passe par un réseau dont le centre est un équipement non maîtrisé.

### Étape 3 — Root Guard

Sur **SW2** :

```text
configure terminal
interface Ethernet0/3
 spanning-tree guard root
end
write memory
```

## Vérification

1. La console de SW2 affiche `%SPANTREE-2-ROOTGUARD_BLOCK: Root guard blocking port Ethernet0/3 on VLAN0010.`
2. Sur SW2 : `show spanning-tree inconsistentports` : `e0/3` est listé, `Root Inconsistent`.
3. Sur SW2 : `show spanning-tree vlan 10`. Le root redevient SW1. Le port `e0/3` est bloqué (`BKN*`).
4. `PC-1` continue de fonctionner : le réseau légitime n'est pas affecté.
5. Pour libérer le port : retire la priorité de SW4 (`no spanning-tree vlan 10 priority 0`). SW2 affiche `%SPANTREE-2-ROOTGUARD_UNBLOCK` et le port revient tout seul.

## Loop Guard (à connaître)

Loop Guard protège contre une panne de liaison à sens unique, qui ferait croire à un port bloqué qu'il n'y a plus de BPDU et le ferait passer en transmission. Il s'active sur les ports non désignés :

```text
configure terminal
spanning-tree loopguard default
end
```

`show spanning-tree summary` affiche `Loopguard is enabled by default`. Une liaison à sens unique ne se reproduit pas dans GNS3 : on vérifie la configuration, pas le déclenchement.

## À retenir

| Protection | Où | Effet |
|---|---|---|
| PortFast + BPDU Guard | Ports utilisateur | Coupe le port si un BPDU arrive |
| Root Guard | Ports vers le bas ou vers l'extérieur | Bloque le port si un BPDU supérieur arrive |
| Loop Guard | Ports non désignés vers le cœur | Empêche une boucle après une panne à sens unique |

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le root ne change pas à l'étape 2 | SW4 a-t-il bien la priorité `0` pour le **VLAN 10**, et le trunk avec SW2 laisse-t-il passer le VLAN 10 ? |
| Root Guard ne déclenche pas | La commande est-elle sur le port de SW2 **vers** SW4 ? |

**Suite : [lab 06](lab-06-avance-depannage-stp.md).**
