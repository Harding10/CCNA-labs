# Lab 02 — La table MAC

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

**Niveau : Junior**

## Objectif

Voir comment un switch apprend les adresses MAC, comment elles vieillissent, et comment ajouter une entrée statique.

## Topologie

```text
PC-A ──(Gi0/1)── SW1 ──(Gi0/2)── PC-B
                  │
               (Gi0/3)
                  │
                 PC-C
```

| Équipement | Adresse |
|---|---|
| PC-A | `192.0.2.10/24` |
| PC-B | `192.0.2.11/24` |
| PC-C | `192.0.2.12/24` |

## Prérequis

[Lab 01](lab-01-junior-configuration-switch.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range GigabitEthernet0/1 - 3
 switchport mode access
 spanning-tree portfast
 no shutdown
end
write memory
```

### PC-A, PC-B, PC-C

```text
PC-A> ip 192.0.2.10/24
PC-B> ip 192.0.2.11/24
PC-C> ip 192.0.2.12/24
```

## Vérification

1. Sur SW1 : `clear mac address-table dynamic`, puis `show mac address-table dynamic`. La table est vide.
2. `PC-A> ping 192.0.2.11 -c 2`. Sur SW1 : `show mac address-table dynamic`. Deux lignes : la MAC de PC-A sur `Gi0/1` et celle de PC-B sur `Gi0/2`. PC-C n'y est pas : il n'a rien envoyé.
3. `PC-C> ping 192.0.2.10 -c 2`. La MAC de PC-C apparaît sur `Gi0/3`.
4. Sur SW1 : `show mac address-table count` : nombre d'entrées dynamiques.
5. Sur SW1 : `show mac address-table aging-time`. Valeur par défaut : 300 secondes. Une entrée disparaît si son équipement reste silencieux plus longtemps.

### Ajouter une entrée statique

1. Relève la MAC de PC-C : `PC-C> show ip` (ligne `MAC`).
2. Sur SW1, avec cette MAC au format Cisco (`0050.7966.6802`, par exemple) :

```text
configure terminal
mac address-table static 0050.7966.6802 vlan 1 interface GigabitEthernet0/3
end
```

3. `show mac address-table static` liste l'entrée. Elle ne vieillit jamais, et `clear mac address-table dynamic` ne la supprime pas.
4. Retire-la : `no mac address-table static 0050.7966.6802 vlan 1 interface GigabitEthernet0/3`.

## À retenir

Le switch apprend l'adresse **source** de chaque trame qu'il reçoit, et l'associe au port d'arrivée. Pour une adresse destination inconnue, il envoie la trame sur tous les ports du VLAN sauf celui d'où elle vient.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Table vide après un ping | Le ping a-t-il réussi ? Sinon vérifie les adresses des PC. |
| La commande statique est refusée | La MAC doit être au format `xxxx.xxxx.xxxx`, avec le bon VLAN. |

**Suite : [lab 03](lab-03-intermediaire-etat-interfaces.md).**
