# Lab 01 — Port Security

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCH-SECURITY-7C3AED?style=for-the-badge" alt="Domaine switch-security">
</div>

**Niveau : Junior**

## Objectif

Limiter un port à un seul appareil connu. Si un autre appareil est branché à la place, le port réagit selon le mode de violation choisi.

## Topologie

```text
PC-A ──(Gi0/1)── SW1 ──(Gi0/0)── (Gi0/0) R1
PC-B (à brancher à la place de PC-A sur Gi0/1 pendant le test)
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `192.0.2.1/24` |
| PC-A | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-B | e0 | `192.0.2.11/24`, passerelle `192.0.2.1` |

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
interface GigabitEthernet0/0
 description VERS-R1
 switchport mode access
 switchport access vlan 10
 no shutdown
exit
interface GigabitEthernet0/1
 description PC-A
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
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
write memory
```

### PC

```text
PC-A> ip 192.0.2.10/24 192.0.2.1
PC-B> ip 192.0.2.11/24 192.0.2.1
```

## Vérification

### Apprentissage

1. `PC-A> ping 192.0.2.1 -c 3` : succès. Le switch apprend la MAC de PC-A.
2. Sur SW1 : `show port-security interface GigabitEthernet0/1`. `Port Status: Secure-up`, `Maximum MAC Addresses: 1`, `Total MAC Addresses: 1`, `Sticky MAC Addresses: 1`, `Violation Mode: Shutdown`.
3. Sur SW1 : `show port-security address`. La MAC de PC-A est listée, type `SecureSticky`.
4. Sur SW1 : `show running-config interface GigabitEthernet0/1`. Une ligne `switchport port-security mac-address sticky <MAC>` a été ajoutée toute seule.

### Violation

1. Dans GNS3, débranche PC-A de `SW1 Gi0/1` et branche **PC-B** à sa place.
2. `PC-B> ping 192.0.2.1 -c 3`. Le ping échoue.
3. Sur la console de SW1 : `%PM-4-ERR_DISABLE: psecure-violation error detected on Gi0/1, putting Gi0/1 in err-disable state`.
4. Sur SW1 : `show interfaces status err-disabled` liste `Gi0/1`. `show port-security interface GigabitEthernet0/1` : `Port Status: Secure-shutdown`, `Security Violation Count: 1`.

### Récupérer le port

1. Rebranche PC-A à la place de PC-B.
2. Sur SW1 : `interface GigabitEthernet0/1`, `shutdown`, puis `no shutdown`.
3. `PC-A> ping 192.0.2.1 -c 2` : succès.

## Les trois modes de violation

| Mode | Paquet de l'intrus | Port | Journal |
|---|---|---|---|
| `protect` | Jeté | Reste actif | Rien |
| `restrict` | Jeté | Reste actif | Message et compteur |
| `shutdown` (défaut) | Jeté | **Coupé** (`err-disabled`) | Message et compteur |

Essaie `restrict` : `interface GigabitEthernet0/1`, `switchport port-security violation restrict`. Remets PC-B : le port reste actif, PC-B est ignoré, et `show port-security interface` compte les violations.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `switchport port-security` est refusé | Le port est-il en `switchport mode access` ? |
| Aucune MAC apprise | Le PC a-t-il envoyé du trafic ? Fais un ping. |
| PC-A est bloqué après le test | `show interfaces status err-disabled` : fais `shutdown` puis `no shutdown`. |

**Suite : [lab 02](lab-02-intermediaire-dhcp-snooping.md).**
