# Lab 01 — Créer des VLAN et affecter les ports

<div align="center">
  <img src="https://img.shields.io/badge/LAB-01-2563EB?style=for-the-badge" alt="Lab 01">
  <img src="https://img.shields.io/badge/NIVEAU-JUNIOR-059669?style=for-the-badge" alt="Niveau junior">
  <img src="https://img.shields.io/badge/DOMAINE-VLAN-7C3AED?style=for-the-badge" alt="Domaine vlan">
</div>

**Niveau : Junior**

## Objectif

Créer deux VLAN sur un switch, y affecter des ports en access, et vérifier que deux PC du même réseau IP ne peuvent plus se joindre s'ils sont dans des VLAN différents.

## Scénario professionnel

Vous êtes technicien réseau dans une PME qui souhaite séparer les postes des collaborateurs et ceux des visiteurs sur SW1. Les quatre PC utilisent la même plage `192.0.2.0/24`, sans aucune isolation de niveau 2. Vous devez déployer les VLAN 10 (`BUREAU`) et 20 (`INVITES`) pour cloisonner les domaines de diffusion.

Votre mission consiste à :

1. Créer les VLAN 10 et 20 sur SW1.
2. Affecter `e0/1-2` (PC-1, PC-2) au VLAN 10 et `e0/3-4` (PC-3, PC-4) au VLAN 20.
3. Tester la connectivité intra-VLAN et confirmer l'isolation entre PC-1 et PC-3.
4. Vérifier `show vlan brief` et la table MAC du VLAN 20.

## Topologie

```text
PC-1 (VLAN 10) ──(e0/1)┐
PC-2 (VLAN 10) ──(e0/2)┤ SW1
PC-3 (VLAN 20) ──(e0/3)┤
PC-4 (VLAN 20) ──(e0/4)┘
```

| Équipement | Adresse | VLAN |
|---|---|---|
| PC-1 | `192.0.2.10/24` | 10 BUREAU |
| PC-2 | `192.0.2.11/24` | 10 BUREAU |
| PC-3 | `192.0.2.12/24` | 20 INVITES |
| PC-4 | `192.0.2.13/24` | 20 INVITES |

Les quatre PC ont volontairement la **même** plage d'adresses : seul le VLAN les sépare.

## Prérequis

[Switch de base, lab 02](../03-Switch-de-base/lab-02-junior-table-mac.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
vlan 20
 name INVITES
exit
interface range Ethernet0/1 - 2
 description BUREAU
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
exit
interface range Ethernet0/3 - 4
 description INVITES
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown
end
write memory
```

**Explication :**

- `vlan 10` / `name BUREAU` : crée le VLAN 10 et lui attribue un nom explicite (idem pour le VLAN 20 `INVITES`).
- `interface range Ethernet0/1 - 2` : applique simultanément la configuration aux ports de PC-1 et PC-2.
- `switchport mode access` : force les ports en mode accès (un seul VLAN de données).
- `switchport access vlan 10` : affecte les ports au VLAN 10 (et `20` pour `Ethernet0/3 - 4`).
- `spanning-tree portfast` : fait passer immédiatement les ports d'accès en état `forwarding` pour les PC.

### PC

```text
PC-1> ip 192.0.2.10/24
PC-2> ip 192.0.2.11/24
PC-3> ip 192.0.2.12/24
PC-4> ip 192.0.2.13/24
```

## Vérification

1. Sur SW1 : `show vlan brief`. Les VLAN 10 et 20 existent, avec `e0/1-2` dans le premier et `e0/3-4` dans le second. Le VLAN 1 contient les autres ports.
2. `PC-1> ping 192.0.2.11 -c 2` : **succès**, même VLAN.
3. `PC-3> ping 192.0.2.13 -c 2` : **succès**, même VLAN.
4. `PC-1> ping 192.0.2.12 -c 2` : **échec**. PC-3 a une adresse du même réseau, mais le switch ne laisse pas la demande ARP de PC-1 traverser vers le VLAN 20.
5. Sur SW1 : `show mac address-table vlan 20`. Seules les MAC de PC-3 et PC-4 apparaissent.
6. Sur SW1 : `show interfaces Ethernet0/1 switchport`. Lis `Administrative Mode: static access` et `Access Mode VLAN: 10 (BUREAU)`.

## À retenir

Un VLAN, c'est un domaine de diffusion séparé : une trame de diffusion (comme ARP) reste dans son VLAN. Pour faire communiquer deux VLAN, il faut un routeur (dossier Inter-VLAN).

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Un port apparaît dans le mauvais VLAN | `show vlan brief`, puis `show running-config interface GigabitEthernet0/x`. |
| Le ping entre PC du même VLAN échoue | Adresses des PC (`show ip`) et état du port (`show interfaces status`). |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Créer et nommer les VLAN 10 (`BUREAU`) et 20 (`INVITES`) sur SW1.
- [ ] Affecter `Ethernet0/1 - 2` au VLAN 10 et `Ethernet0/3 - 4` au VLAN 20 en mode `access`.
- [ ] Vérifier la présence et l'affectation des ports avec `show vlan brief`.
- [ ] Confirmer que PC-1 joint PC-2 et PC-3 joint PC-4, mais que PC-1 ne joint pas PC-3 malgré le même réseau IP.
- [ ] Contrôler les adresses MAC apprises dans le VLAN 20 avec `show mac address-table vlan 20`.

**Résultat attendu :** SW1 isole les domaines de diffusion des VLAN 10 et 20 sur un même plan d'adressage `192.0.2.0/24`.

**Suite : [lab 02](lab-02-intermediaire-vlan-voix.md).**
