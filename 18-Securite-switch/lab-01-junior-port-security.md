# Lab 01 — Port Security

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCH-SECURITY-7C3AED?style=for-the-badge" alt="Domaine switch-security">
</div>

**Niveau : Junior**

## Objectif

Limiter un port à un seul appareil connu. Si un autre appareil est branché à la place, le port réagit selon le mode de violation choisi.

## Scénario professionnel

Vous êtes technicien réseau sur un site de bureaux équipé du commutateur d'accès SW1 (VLAN 10 `BUREAU`), relié au routeur R1 (`192.0.2.1/24`).

Pour éviter qu'un visiteur ou un collaborateur ne branche un équipement personnel sur la prise murale dédiée à PC-1 (`192.0.2.10`), la politique de sécurité impose de n'autoriser qu'une seule adresse MAC apprise automatiquement sur le port `e0/1`.

Votre mission consiste à :

1. Configurer SW1, R1 et les postes, puis activer Port Security sur `e0/1` avec apprentissage `sticky` et mode `shutdown`.
2. Vérifier l'apprentissage automatique de l'adresse MAC de PC-1.
3. Simuler le remplacement de PC-1 par PC-2 (`192.0.2.11`) et observer la mise en erreur du port.
4. Remettre le port en service et comparer le comportement avec le mode `restrict`.

## Topologie

```text
PC-1 ──(e0/1)── SW1 ──(e0/0)── (f0/0) R1
PC-2 (à brancher à la place de PC-1 sur e0/1 pendant le test)
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` |
| PC-1 | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-2 | e0 | `192.0.2.11/24`, passerelle `192.0.2.1` |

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
exit
interface Ethernet0/0
 description VERS-R1
 switchport mode access
 switchport access vlan 10
 no shutdown
exit
interface Ethernet0/1
 description PC-1
 switchport mode access
 switchport access vlan 10
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 spanning-tree portfast
 no shutdown
end
write memory
```

`switchport mode access` doit être posé **avant** `switchport port-security` : le port ne peut pas être dynamique. `sticky` apprend l'adresse MAC du premier appareil qui parle et l'écrit dans la configuration.

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
write memory
```

### PC

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
PC-2> ip 192.0.2.11/24 192.0.2.1
```

## Vérification

### Apprentissage

1. `PC-1> ping 192.0.2.1 -c 3` : succès. Le switch apprend la MAC de PC-1.
2. Sur SW1 : `show port-security interface Ethernet0/1`. `Port Status: Secure-up`, `Maximum MAC Addresses: 1`, `Total MAC Addresses: 1`, `Sticky MAC Addresses: 1`, `Violation Mode: Shutdown`.
3. Sur SW1 : `show port-security address`. La MAC de PC-1 est listée, type `SecureSticky`.
4. Sur SW1 : `show running-config interface Ethernet0/1`. Une ligne `switchport port-security mac-address sticky <MAC>` a été ajoutée toute seule.

### Violation

1. Dans GNS3, débranche PC-1 de `SW1 e0/1` et branche **PC-2** à sa place.
2. `PC-2> ping 192.0.2.1 -c 3`. Le ping échoue.
3. Sur la console de SW1 : `%PM-4-ERR_DISABLE: psecure-violation error detected on e0/1, putting e0/1 in err-disable state`.
4. Sur SW1 : `show interfaces status err-disabled` liste `e0/1`. `show port-security interface Ethernet0/1` : `Port Status: Secure-shutdown`, `Security Violation Count: 1`.

### Récupérer le port

1. Rebranche PC-1 à la place de PC-2.
2. Sur SW1 : `interface Ethernet0/1`, `shutdown`, puis `no shutdown`.
3. `PC-1> ping 192.0.2.1 -c 2` : succès.

## Les trois modes de violation

| Mode | Paquet de l'intrus | Port | Journal |
|---|---|---|---|
| `protect` | Jeté | Reste actif | Rien |
| `restrict` | Jeté | Reste actif | Message et compteur |
| `shutdown` (défaut) | Jeté | **Coupé** (`err-disabled`) | Message et compteur |

Essaie `restrict` : `interface Ethernet0/1`, `switchport port-security violation restrict`. Remets PC-2 : le port reste actif, PC-2 est ignoré, et `show port-security interface` compte les violations.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `switchport port-security` est refusé | Le port est-il en `switchport mode access` ? |
| Aucune MAC apprise | Le PC a-t-il envoyé du trafic ? Fais un ping. |
| PC-1 est bloqué après le test | `show interfaces status err-disabled` : fais `shutdown` puis `no shutdown`. |

**Suite : [lab 02](lab-02-intermediaire-dhcp-snooping.md).**
