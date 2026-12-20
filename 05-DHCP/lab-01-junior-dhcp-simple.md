# Lab 01 — DHCP simple : R1 distribue les adresses

<div align="center">
  <img src="https://img.shields.io/badge/NIVEAU-Junior-16A34A?style=for-the-badge" alt="Niveau Junior">
  <img src="https://img.shields.io/badge/PLATEFORME-GNS3-0891B2?style=for-the-badge" alt="Plateforme GNS3">
  <img src="https://img.shields.io/badge/DOMAINE-DHCP-7C3AED?style=for-the-badge" alt="Domaine dhcp">
</div>

**Niveau : Junior**

## Objectif

R1 devient serveur DHCP. Deux PC reçoivent automatiquement adresse, masque et passerelle. Tu configures aussi SW1 : VLAN 10 et ports en access.

## Topologie

```text
PC-A ──(Gi0/1)── SW1 ──(Gi0/0)── (Gi0/0) R1
PC-B ──(Gi0/2)──┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `192.0.2.1/24` (fixe) |
| PC-A, PC-B | e0 | DHCP |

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
interface GigabitEthernet0/0
 description VERS-R1
 switchport mode access
 switchport access vlan 10
 no shutdown
exit
interface range GigabitEthernet0/1 - 2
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
interface GigabitEthernet0/0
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

### PC-A et PC-B

Rien à configurer : ils demandent leur adresse à l'étape suivante.

## Vérification

1. Sur PC-A : `ip dhcp -d`. Tu vois les quatre étapes Discover, Offer, Request, Ack, puis l'adresse reçue.
2. Sur PC-A : `show ip`. Tu dois lire `192.0.2.100/24`, passerelle `192.0.2.1` et serveur DHCP `192.0.2.1`.
3. Sur PC-B : `ip dhcp` puis `show ip`. Adresse attendue : `192.0.2.101/24`.
4. Sur R1 : `show ip dhcp binding`. Deux lignes, `192.0.2.100` et `192.0.2.101`, chacune avec une adresse MAC.
5. Sur R1 : `show ip dhcp pool`. `Leased addresses` vaut 2.
6. Sur PC-A : `ping 192.0.2.1` puis `ping 192.0.2.101`. Les deux répondent.

### Voir le DORA côté serveur

Sur R1 : `debug ip dhcp server packet`. Sur PC-A : `ip dhcp -x` puis `ip dhcp`. R1 affiche des lignes contenant DHCPDISCOVER, DHCPOFFER, DHCPREQUEST et DHCPACK. Arrête avec `undebug all`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le PC n'obtient pas d'adresse | `show ip dhcp pool` sur R1, puis `show vlan brief` sur SW1 (les 3 ports sont-ils en VLAN 10 ?). Relance `ip dhcp` après 30 s. |
| Le PC a une adresse mais le ping vers `192.0.2.1` échoue | `show ip interface brief` sur R1 : Gi0/0 doit être `up up`. |
| Une seule adresse distribuée pour deux PC | Les deux PC sont-ils bien dans le même VLAN ? |

## Remise à zéro

Sur chaque PC : `ip dhcp -x`. Sur R1 : `clear ip dhcp binding *`.

**Suite : [lab 02](lab-02-junior-dhcp-options-bail.md).**
