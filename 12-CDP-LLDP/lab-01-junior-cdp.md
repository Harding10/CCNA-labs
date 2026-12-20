# Lab 01 — CDP : découvrir ses voisins

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-CDP-LLDP-7C3AED?style=for-the-badge" alt="Domaine cdp-lldp">
</div>

**Niveau : Junior**

## Objectif

Lire la table des voisins CDP d'un routeur et d'un switch, obtenir le détail d'un voisin, puis désactiver CDP où il ne doit pas fonctionner.

## Topologie

```text
R1 ──(Gi0/0)────(Gi0/0)── SW1 ──(Gi0/1)────(Gi0/0)── SW2
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `192.0.2.1/24` |
| SW1 | Vlan1 | `192.0.2.11/24` |
| SW2 | Vlan1 | `192.0.2.12/24` |

## Prérequis

[Switch de base, lab 01](../03-Switch-de-base/lab-01-junior-configuration-switch.md).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
write memory
```

### SW1

```text
enable
configure terminal
hostname SW1
interface range GigabitEthernet0/0 - 1
 switchport mode access
 no shutdown
exit
interface Vlan1
 ip address 192.0.2.11 255.255.255.0
 no shutdown
end
write memory
```

### SW2

```text
enable
configure terminal
hostname SW2
interface GigabitEthernet0/0
 switchport mode access
 no shutdown
exit
interface Vlan1
 ip address 192.0.2.12 255.255.255.0
 no shutdown
end
write memory
```

CDP est actif par défaut : il n'y a rien à activer.

## Vérification

1. Sur SW1 : `show cdp neighbors`. Deux lignes : `R1` vu par `Gi0/0`, `SW2` vu par `Gi0/1`. Colonnes utiles : `Local Intrfce` (ton port), `Port ID` (le port de l'autre côté), `Platform`.
2. Sur SW1 : `show cdp neighbors detail`. Pour chaque voisin : `Device ID`, `IP address`, `Platform`, version d'IOS, et les deux ports.
3. Sur R1 : `show cdp neighbors`. Un seul voisin direct : SW1. R1 ne voit pas SW2 : CDP ne dépasse jamais le voisin direct.
4. Sur R1 : `show cdp interface`. CDP est actif sur `Gi0/0`, avec ses minuteurs (envoi toutes les 60 s).
5. Sur SW1 : `show cdp traffic`. Les compteurs de paquets CDP envoyés et reçus.

### Désactiver CDP

Sur un lien vers un réseau extérieur, CDP n'a pas sa place (il révèle le modèle et la version d'IOS).

1. Sur SW1, désactive-le sur un port : `interface GigabitEthernet0/1` puis `no cdp enable`. Sur SW1, `SW2` disparaît de `show cdp neighbors` après quelques minutes (ou immédiatement après `clear cdp table`).
2. Remets `cdp enable`.
3. Pour tout désactiver sur l'équipement : `no cdp run` (global), et `cdp run` pour le réactiver.

## À retenir

CDP fonctionne en couche 2 : pas besoin d'adresse IP pour voir ses voisins. Il ne voit que les voisins directs.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Table vide | Les interfaces sont-elles `up up` ? Attends une minute : CDP envoie toutes les 60 s. |
| Un voisin manque | `show cdp interface` : CDP est-il actif sur ce port ? `no cdp run` global ? |

**Suite : [lab 02](lab-02-junior-lldp.md).**
