# Lab 01 — OSPF entre deux routeurs

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-OSPF-7C3AED?style=for-the-badge" alt="Domaine ospf">
</div>

**Niveau : Junior**

## Objectif

Activer OSPF sur deux routeurs, vérifier qu'ils deviennent voisins, et que chacun apprend le réseau de l'autre sans route statique.

## Scénario professionnel

Vous êtes technicien réseau chargé d'interconnecter deux sites représentés par `192.0.2.0/24` (R1) et `203.0.113.0/24` (R2), reliés par la liaison `10.0.12.0/30`. Pour préparer une future extension de l'infrastructure sans multiplier les routes statiques, votre équipe vous demande de déployer le protocole de routage dynamique OSPF en zone 0.

Votre mission consiste à :

1. Configurer le processus `router ospf 1` sur R1 et R2 en annonçant les réseaux connectés dans l'`area 0`.
2. Vérifier l'établissement du voisinage OSPF jusqu'à l'état `FULL` avec `show ip ospf neighbor`.
3. Contrôler les routes `O` apprises dans la table de routage et la connectivité entre les deux loopbacks.
4. Inspecter les interfaces actives et les paramètres du protocole avec `show ip ospf interface brief` et `show ip protocols`.

## Topologie

```text
R1 (Loopback0) ──(f0/0)────(f0/0)── R2 (Loopback0)
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Loopback0 | `192.0.2.1/24` |
| R1 | f0/0 | `10.0.12.1/30` |
| R2 | f0/0 | `10.0.12.2/30` |
| R2 | Loopback0 | `203.0.113.1/24` |

## Prérequis

[Routage statique, lab 01](../13-Routage-statique/lab-01-junior-lire-table-routage.md).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface Loopback0
 ip address 192.0.2.1 255.255.255.0
 ip ospf network point-to-point
exit
interface FastEthernet0/0
 ip address 10.0.12.1 255.255.255.252
 no shutdown
exit
router ospf 1
 network 10.0.12.0 0.0.0.3 area 0
 network 192.0.2.0 0.0.0.255 area 0
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
interface Loopback0
 ip address 203.0.113.1 255.255.255.0
 ip ospf network point-to-point
exit
interface FastEthernet0/0
 ip address 10.0.12.2 255.255.255.252
 no shutdown
exit
router ospf 1
 network 10.0.12.0 0.0.0.3 area 0
 network 203.0.113.0 0.0.0.255 area 0
end
write memory
```

`router ospf 1` : le `1` est un numéro local au routeur, sans lien avec l'autre. `network ... area 0` indique quelles interfaces participent à OSPF. Le masque y est un **masque inversé** (wildcard) : `0.0.0.3` pour un `/30`, `0.0.0.255` pour un `/24`.

## Vérification

1. Sur R1 : `show ip ospf neighbor`. Un voisin, dont l'identifiant est le router-id de R2 (ici `203.0.113.1`, l'adresse de sa loopback), état **`FULL/DR`** ou **`FULL/BDR`** : sur un lien Ethernet, OSPF élit un routeur désigné (DR) et un suppléant (BDR), même à deux. C'est l'objet du lab 03. `FULL` signifie que les deux routeurs ont échangé toute leur base.
2. Sur R1 : `show ip route ospf`. Une ligne `O  203.0.113.0/24 [110/2] via 10.0.12.2`. `110` est la distance administrative d'OSPF, `2` le coût.
3. Sur R1 : `ping 203.0.113.1 source Loopback0`. Succès : le retour est connu grâce à OSPF.
4. Sur R1 : `show ip ospf interface brief`. Les interfaces `f0/0` et `Lo0` en `Area 0`, avec leur coût.
5. Sur R1 : `show ip protocols`. Le processus OSPF 1, le router-id, les réseaux annoncés.

## À retenir

- OSPF utilise des **messages Hello** pour trouver ses voisins. Deux routeurs deviennent voisins s'ils sont sur le même réseau, dans la même zone, avec des paramètres identiques.
- Le router-id est choisi automatiquement : l'adresse la plus haute des loopbacks, sinon des interfaces. On le fixe à la main au lab suivant.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Aucun voisin | `show ip ospf interface brief` : l'interface est-elle dans OSPF ? Les deux côtés sont-ils dans la même zone ? |
| Voisin en `INIT` ou `2WAY` figé | Les paramètres Hello ne correspondent pas : `show ip ospf interface FastEthernet0/0`. |
| La route `O` manque | Le réseau est-il dans une commande `network` de l'**autre** routeur ? |

**Suite : [lab 02](lab-02-intermediaire-router-id-passive.md).**
