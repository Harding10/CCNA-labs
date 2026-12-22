# Lab 01 — Configuration de base d'un switch

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

**Niveau : Junior**

## Objectif

Donner un nom au switch, protéger l'accès, lui donner une adresse de gestion et le joindre depuis un PC.

## Scénario professionnel

Vous êtes technicien réseau junior chargé de préparer un commutateur neuf (`SW1`) avant son déploiement en baie. Le service informatique exige une configuration d'administration minimale : nom d'hôte, accès privilégié protégé, bannière légale, confort console et interface de gestion joignable depuis le poste d'administration `PC-1` dans le réseau `192.0.2.0/24`.

Votre mission consiste à :

1. Appliquer le nom d'hôte, la bannière, la protection des mots de passe et les réglages de console sur `SW1`.
2. Configurer l'interface de gestion `Vlan1` (`192.0.2.2/24`), la passerelle par défaut (`192.0.2.1`) et le port `Ethernet0/1`.
3. Configurer `PC-1` et vérifier la joignabilité du switch par `ping`.
4. Contrôler l'affichage de la bannière, la demande de mot de passe et l'état des interfaces.

## Topologie

```text
PC-1 ──(e0/1)── SW1
```

| Équipement | Interface | Adresse |
|---|---|---|
| SW1 | Vlan 1 (SVI) | `192.0.2.2/24` |
| SW1 | passerelle de gestion | `192.0.2.1` |
| PC-1 | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |

La passerelle `192.0.2.1` n'existe pas dans ce lab : elle sert seulement à compléter la configuration de gestion.

## Prérequis

Aucun.

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
no ip domain-lookup
enable secret Lab-Enable-2026
service password-encryption
banner motd #Acces reserve - laboratoire#
line console 0
 logging synchronous
 exec-timeout 10 0
exit
interface Vlan1
 description GESTION
 ip address 192.0.2.2 255.255.255.0
 no shutdown
exit
ip default-gateway 192.0.2.1
interface Ethernet0/1
 description PC-1
 switchport mode access
 spanning-tree portfast
 no shutdown
end
write memory
```

### PC-1

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
```

Le mot de passe `Lab-Enable-2026` est un exemple de laboratoire : n'utilise jamais un mot de passe public sur un vrai équipement.

## Vérification

1. Sur PC-1 : `ping 192.0.2.2 -c 3`. Le switch répond : il est joignable pour sa gestion.
2. Sur SW1 : `show ip interface brief`. `Vlan1` porte `192.0.2.2` et est `up up` (si le port de PC-1 est branché).
3. Sur SW1 : `show interfaces status`. `e0/1` est `connected`.
4. Ferme la session (`exit`) puis ouvre-la de nouveau : la bannière s'affiche. `enable` demande le mot de passe.
5. `show running-config | include secret` : le mot de passe n'apparaît **pas** en clair, seulement son empreinte.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `Vlan1` est `down` | Aucun port actif dans le VLAN 1 : branche PC-1 et attends quelques secondes. |
| Le ping échoue | Adresse et masque de PC-1 (`show ip`), puis `show interfaces Vlan1`. |
| Une faute de frappe fait attendre la console | `no ip domain-lookup` est-il bien appliqué ? |

**Suite : [lab 02](lab-02-junior-table-mac.md).**
