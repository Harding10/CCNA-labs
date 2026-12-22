# Lab 01 — DHCP simple : R1 distribue les adresses

<div align="center">
  <img src="https://img.shields.io/badge/LAB-01-2563EB?style=for-the-badge" alt="Lab 01">
  <img src="https://img.shields.io/badge/NIVEAU-JUNIOR-059669?style=for-the-badge" alt="Niveau junior">
  <img src="https://img.shields.io/badge/DOMAINE-DHCP-7C3AED?style=for-the-badge" alt="Domaine dhcp">
</div>

**Niveau : Junior**

## Objectif

R1 devient serveur DHCP. Deux PC reçoivent automatiquement adresse, masque et passerelle. Tu configures aussi SW1 : VLAN 10 et ports en access.

## Scénario professionnel

Vous êtes technicien réseau dans une petite agence qui souhaite abandonner l'adressage IP manuel des postes utilisateurs. Le routeur `R1` (`192.0.2.1/24`) doit désormais distribuer automatiquement les paramètres réseau aux postes `PC-1` et `PC-2` raccordés au VLAN 10 (`BUREAU`) sur `SW1`.

Votre mission consiste à :

1. Configurer le VLAN 10 et les ports d'accès sur `SW1`, ainsi que l'interface `FastEthernet0/0` de `R1`.
2. Définir les exclusions et le pool DHCP `BUREAU` (`192.0.2.100` à `192.0.2.149`) sur `R1`.
3. Demander un bail DHCP sur `PC-1` et `PC-2` et observer l'échange DORA.
4. Vérifier les baux actifs (`show ip dhcp binding`), les compteurs du pool et la connectivité IP.

## Topologie

```text
PC-1 ──(e0/1)── SW1 ──(e0/0)── (f0/0) R1
PC-2 ──(e0/2)──┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` (fixe) |
| PC-1, PC-2 | e0 | DHCP |

Pool distribué : `192.0.2.100` à `192.0.2.149`. Adresses exclues : `.1` à `.99` et `.150` à `.254`.

## Prérequis

Aucun. C'est le premier lab DHCP.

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
interface range Ethernet0/1 - 2
 description PC
 switchport mode access
 switchport access vlan 10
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
 description LAN-BUREAU
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp excluded-address 192.0.2.150 192.0.2.254
ip dhcp pool BUREAU
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
 lease 0 2
end
write memory
```

### PC-1 et PC-2

Rien à configurer : ils demandent leur adresse à l'étape suivante.

## Vérification

1. Sur PC-1 : `ip dhcp -d`. Tu vois les quatre étapes Discover, Offer, Request, Ack, puis l'adresse reçue.
2. Sur PC-1 : `show ip`. Tu dois lire `192.0.2.100/24`, passerelle `192.0.2.1` et serveur DHCP `192.0.2.1`.
3. Sur PC-2 : `ip dhcp` puis `show ip`. Adresse attendue : `192.0.2.101/24`.
4. Sur R1 : `show ip dhcp binding`. Deux lignes, `192.0.2.100` et `192.0.2.101`, chacune avec une adresse MAC.
5. Sur R1 : `show ip dhcp pool`. `Leased addresses` vaut 2.
6. Sur PC-1 : `ping 192.0.2.1` puis `ping 192.0.2.101`. Les deux répondent.

### Voir le DORA côté serveur

Sur R1 : `debug ip dhcp server packet`. Sur PC-1 : `ip dhcp -x` puis `ip dhcp`. R1 affiche des lignes contenant DHCPDISCOVER, DHCPOFFER, DHCPREQUEST et DHCPACK. Arrête avec `undebug all`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le PC n'obtient pas d'adresse | `show ip dhcp pool` sur R1, puis `show vlan brief` sur SW1 (les 3 ports sont-ils en VLAN 10 ?). Relance `ip dhcp` après 30 s. |
| Le PC a une adresse mais le ping vers `192.0.2.1` échoue | `show ip interface brief` sur R1 : f0/0 doit être `up up`. |
| Une seule adresse distribuée pour deux PC | Les deux PC sont-ils bien dans le même VLAN ? |

## Remise à zéro

Sur chaque PC : `ip dhcp -x`. Sur R1 : `clear ip dhcp binding *`.

**Suite : [lab 02](lab-02-junior-dhcp-options-bail.md).**
