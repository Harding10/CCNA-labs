# Lab 03 — Élection du DR et du BDR

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-OSPF-7C3AED?style=for-the-badge" alt="Domaine ospf">
</div>

**Niveau : Intermédiaire**

## Objectif

Sur un réseau Ethernet partagé par trois routeurs, voir comment OSPF élit un routeur désigné (DR) et un suppléant (BDR), les influencer avec les priorités, et constater que l'élection ne change pas toute seule.

## Scénario professionnel

Vous êtes administrateur réseau sur un segment Ethernet partagé (`192.0.2.0/24`) interconnecté par SW1 et regroupant trois routeurs : R1 (`192.0.2.1`), R2 (`192.0.2.2`) et R3 (`192.0.2.3`). Pour maîtriser la répartition des rôles OSPF, votre architecte souhaite que R1 soit routeur désigné (DR), R2 suppléant (BDR) et que R3 ne participe jamais à l'élection.

Votre mission consiste à :

1. Configurer les priorités OSPF (`100` sur R1, `50` sur R2, `0` sur R3) sur `FastEthernet0/0`.
2. Vérifier l'élection effective du DR, du BDR et du `DROTHER` avec `show ip ospf neighbor` et `show ip ospf interface`.
3. Augmenter la priorité de R2 à `200` et constater l'absence de préemption tant que le DR reste actif.
4. Recharger le processus OSPF sur R1 pour observer la nouvelle répartition des rôles DR/BDR.

## Topologie

```text
R1 ──(f0/0)──┐
R2 ──(f0/0)──┤ SW1
R3 ──(f0/0)──┘
```

Détail : `R1 f0/0` sur `SW1 e0/0`, `R2 f0/0` sur `SW1 e0/1`, `R3 f0/0` sur `SW1 e0/2`.

| Équipement | Interface | Adresse | Priorité OSPF |
|---|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` | 100 |
| R2 | f0/0 | `192.0.2.2/24` | 50 |
| R3 | f0/0 | `192.0.2.3/24` | 0 |

## Prérequis

[Lab 02](lab-02-intermediaire-router-id-passive.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range Ethernet0/0 - 2
 switchport mode access
 spanning-tree portfast
 no shutdown
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 ip ospf priority 100
 no shutdown
exit
router ospf 1
 router-id 1.1.1.1
 network 192.0.2.0 0.0.0.255 area 0
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 ip address 192.0.2.2 255.255.255.0
 ip ospf priority 50
 no shutdown
exit
router ospf 1
 router-id 2.2.2.2
 network 192.0.2.0 0.0.0.255 area 0
end
write memory
```

### R3

```text
enable
configure terminal
hostname R3
interface FastEthernet0/0
 ip address 192.0.2.3 255.255.255.0
 ip ospf priority 0
 no shutdown
exit
router ospf 1
 router-id 3.3.3.3
 network 192.0.2.0 0.0.0.255 area 0
end
write memory
```

## Vérification

Attends environ 40 secondes (le délai d'attente de l'élection).

1. Sur R3 : `show ip ospf neighbor`. `1.1.1.1` en `FULL/DR`, `2.2.2.2` en `FULL/BDR`.
2. Sur R1 : `show ip ospf interface FastEthernet0/0`. Lis : `Network Type BROADCAST`, `State DR`, `Priority 100`, et les lignes `Designated Router` et `Backup Designated Router`.
3. Sur R3 : `show ip ospf interface FastEthernet0/0`. `State DROTHER` : R3 n'est ni DR ni BDR. Avec la priorité `0`, il ne peut **jamais** le devenir.

### L'élection ne préempte pas

1. Sur R2 : `interface FastEthernet0/0` puis `ip ospf priority 200`.
2. Sur R3 : `show ip ospf neighbor`. R1 est **toujours** DR, malgré la priorité de R2 plus haute.
3. Sur R1 : `clear ip ospf process` (réponds `yes`). Attends la reconvergence.
4. `show ip ospf neighbor` sur R3 : R2 est maintenant `FULL/DR` et R1 `FULL/BDR`. Quand R1 a disparu, le BDR (R2) a été promu DR, puis R1 est revenu comme BDR.

## À retenir

- Critères : priorité la plus haute, puis router-id le plus haut. Priorité `0` : jamais candidat.
- Une élection qui a eu lieu n'est jamais refaite parce qu'un meilleur candidat arrive : il faut que le DR disparaisse.
- Le DR et le BDR existent pour limiter le nombre d'échanges sur un réseau partagé. Sur un lien entre deux routeurs seulement, on évite l'élection avec `ip ospf network point-to-point` sur les deux interfaces.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Aucun DR | Attends 40 s. `show ip ospf neighbor` : les trois routeurs sont-ils en `FULL` ou `2WAY` ? |
| Un voisin reste en `INIT` | Même zone et mêmes minuteurs : `show ip ospf interface`. |

**Suite : [lab 04](lab-04-intermediaire-cout-route-par-defaut.md).**
