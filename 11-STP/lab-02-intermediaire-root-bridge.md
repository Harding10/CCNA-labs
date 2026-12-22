# Lab 02 — Choisir le root bridge et répartir la charge

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STP-7C3AED?style=for-the-badge" alt="Domaine stp">
</div>

**Niveau : Intermédiaire**

## Objectif

Ne plus laisser le hasard des adresses MAC choisir le root bridge : fixer SW1 comme racine du VLAN 10 et SW2 comme racine du VLAN 20. Chaque VLAN utilise ainsi un chemin différent.

## Scénario professionnel

Vous êtes administrateur réseau sur la boucle SW1–SW2–SW3. L'élection STP par défaut laisse le hasard des adresses MAC décider du root bridge et concentre le trafic des VLAN 10 et 20 sur un même chemin. Vous devez répartir la charge en fixant SW1 racine du VLAN 10 et SW2 racine du VLAN 20.

Votre mission consiste à :

1. Fixer sur SW1 les priorités `4096` (VLAN 10) et `8192` (VLAN 20).
2. Fixer sur SW2 les priorités `4096` (VLAN 20) et `8192` (VLAN 10).
3. Vérifier les deux racines avec `show spanning-tree vlan 10`, `vlan 20` et `summary`.
4. Confirmer sur SW3 que les ports `Root` suivent deux chemins distincts et tester les pings.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[Lab 01](lab-01-junior-observer-stp.md). Reprends la configuration complète du lab 01 (SW1, SW2, SW3 et PC), puis ajoute ce qui suit.

## Configuration

### SW1 (ajouts)

```text
configure terminal
spanning-tree vlan 10 priority 4096
spanning-tree vlan 20 priority 8192
end
write memory
```

### SW2 (ajouts)

```text
configure terminal
spanning-tree vlan 20 priority 4096
spanning-tree vlan 10 priority 8192
end
write memory
```

### SW3

Rien à ajouter : sa priorité par défaut (32768 plus le numéro de VLAN) est la plus haute des trois.

Les priorités sont des multiples de 4096. Plus la valeur est basse, plus le switch est prioritaire.

## Vérification

1. Sur SW1 : `show spanning-tree vlan 10`. Tu lis `This bridge is the root`, avec la priorité `4106` (4096 plus le VLAN 10).
2. Sur SW2 : `show spanning-tree vlan 20`. `This bridge is the root`, priorité `4116`.
3. Sur SW3 : `show spanning-tree vlan 10` puis `vlan 20`. Le port `Root` du VLAN 10 mène vers SW1, celui du VLAN 20 vers SW2 : deux chemins différents.
4. Sur n'importe quel switch : `show spanning-tree summary`. Le résumé liste le root de chaque VLAN.
5. Les pings `PC-1` vers `PC-2` et `PC-3` vers `PC-4` répondent.

## À retenir

Sur Cisco, STP tourne **par VLAN** (PVST+). On répartit la charge en donnant à chaque VLAN un root différent, pour que les liens bloqués d'un VLAN servent à l'autre.

La commande `spanning-tree vlan 10 root primary` fait la même chose en choisissant elle-même une priorité inférieure à celle du root actuel ; fixer la valeur à la main est plus prévisible.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Un autre switch reste root | `show spanning-tree vlan 10` sur lui : sa priorité est-elle plus basse que 4106 ? |
| La priorité est refusée | Elle doit être un multiple de 4096. |

**Suite : [lab 03](lab-03-intermediaire-rapid-pvst.md).**
