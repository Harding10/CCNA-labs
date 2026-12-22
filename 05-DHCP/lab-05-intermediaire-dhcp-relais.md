# Lab 05 — Relais DHCP (`ip helper-address`)

<div align="center">
  <img src="https://img.shields.io/badge/LAB-05-2563EB?style=for-the-badge" alt="Lab 05">
  <img src="https://img.shields.io/badge/NIVEAU-INTERM%C3%89DIAIRE-D97706?style=for-the-badge" alt="Niveau intermédiaire">
  <img src="https://img.shields.io/badge/DOMAINE-DHCP-7C3AED?style=for-the-badge" alt="Domaine dhcp">
</div>

**Niveau : Intermédiaire**

## Objectif

Le serveur DHCP n'est plus sur le même réseau que les clients : il est sur R2. R1 reçoit les demandes des PC et les relaie en unicast vers R2. R1 ne distribue aucune adresse lui-même.

## Scénario professionnel

Vous êtes administrateur réseau chargé de centraliser la distribution d'adresses IP de l'entreprise. Les postes du VLAN 10 (`PC-1` et `PC-2`, réseau `192.0.2.0/24`) ne doivent plus dépendre d'un pool local sur `R1` : le service DHCP est désormais hébergé sur un équipement distant, `R2` (`203.0.113.10/24`), de l'autre côté d'un lien routé.

Votre mission consiste à :

1. Configurer `SW1`, `R1` comme relais DHCP (`ip helper-address 203.0.113.10`) et `R2` comme serveur DHCP avec sa route par défaut.
2. Vérifier que `PC-1` et `PC-2` obtiennent bien leurs adresses dans `192.0.2.100–149`.
3. Confirmer via `show ip dhcp binding` et `show ip dhcp server statistics` que seul `R2` attribue les baux.
4. Retirer puis rétablir temporairement le relais sur `R1` pour valider son rôle indispensable.

## Topologie

```text
PC-1 ──(e0/1)── SW1 ──(e0/0)── (f0/0) R1 (g1/0) ──── (f0/0) R2
PC-2 ──(e0/2)──┘                                        serveur DHCP
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` (côté clients, relais) |
| R1 | g1/0 | `203.0.113.1/24` |
| R2 | f0/0 | `203.0.113.10/24` (serveur DHCP) |
| PC-1, PC-2 | e0 | DHCP |

R2 distribue `192.0.2.100` à `192.0.2.149`.

## Prérequis

[Lab 01](lab-01-junior-dhcp-simple.md) (DHCP sur R1) : tu vas déplacer le serveur.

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

### R1 (relais, sans pool)

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 description LAN-BUREAU
 ip address 192.0.2.1 255.255.255.0
 ip helper-address 203.0.113.10
 no shutdown
exit
interface GigabitEthernet1/0
 description VERS-R2
 ip address 203.0.113.1 255.255.255.0
 no shutdown
end
write memory
```

### R2 (serveur DHCP)

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 description VERS-R1
 ip address 203.0.113.10 255.255.255.0
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 203.0.113.1
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp excluded-address 192.0.2.150 192.0.2.254
ip dhcp pool BUREAU-RELAIS
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
 dns-server 192.0.2.53
 lease 0 2
end
write memory
```

La route par défaut sert à R2 pour renvoyer la réponse vers `192.0.2.1`, l'adresse de R1 côté clients.

### PC-1 et PC-2

```text
ip dhcp
```

## Vérification

1. Sur R1 : `ping 203.0.113.10` répond.
2. Sur PC-1 : `ip dhcp -d` puis `show ip`. Adresse `192.0.2.100/24`, passerelle `192.0.2.1`.
3. Sur PC-2 : `ip dhcp` puis `show ip`. Adresse `192.0.2.101/24`.
4. Sur **R2** : `show ip dhcp binding` : deux baux.
5. Sur **R1** : `show ip dhcp binding` : vide. Preuve que R1 ne fait que relayer.
6. Sur R2 : `show ip dhcp server statistics` : les compteurs de messages DHCPDISCOVER reçus sont supérieurs à 0.

### Casser puis réparer le relais

1. Sur R1, retire le relais : `interface FastEthernet0/0` puis `no ip helper-address 203.0.113.10`.
2. Sur PC-1 : `ip dhcp -x` puis `ip dhcp`. Aucune adresse n'est obtenue.
3. Remets `ip helper-address 203.0.113.10` et redemande. L'adresse revient.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Pas d'adresse | `show running-config interface FastEthernet0/0` sur R1 : la ligne `ip helper-address` est-elle là ? `show ip dhcp server statistics` sur R2 : les Discover arrivent-ils ? |
| Les Discover arrivent sur R2 mais le PC ne reçoit rien | R2 n'a pas de route pour joindre `192.0.2.1` : vérifie `ip route 0.0.0.0 0.0.0.0 203.0.113.1` avec `show ip route`. |
| `service dhcp` désactivé | `show running-config | include service dhcp` : s'il affiche `no service dhcp`, remets `service dhcp`. |

## Remise à zéro

Sur les PC : `ip dhcp -x`. Sur R2 : `clear ip dhcp binding *`.

**Suite : [lab 06](lab-06-avance-depannage-dhcp.md).**
