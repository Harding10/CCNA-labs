# Lab 03 — DHCP et DNS ensemble

<div align="center">
  <img src="https://img.shields.io/badge/LAB-03-2563EB?style=for-the-badge" alt="Lab 03">
  <img src="https://img.shields.io/badge/NIVEAU-INTERM%C3%89DIAIRE-D97706?style=for-the-badge" alt="Niveau intermédiaire">
  <img src="https://img.shields.io/badge/DOMAINE-DNS-7C3AED?style=for-the-badge" alt="Domaine dns">
</div>

**Niveau : Intermédiaire**

## Objectif

R1 distribue les adresses **et** annonce son propre DNS : les PC reçoivent tout automatiquement et trouvent le serveur par son nom. Le trafic traverse deux switches reliés par un trunk.

## Scénario professionnel

Vous êtes administrateur réseau dans une entreprise répartie sur deux switches (`SW1` et `SW2`) interconnectés par un trunk `802.1Q` dans le VLAN 10 (`BUREAU`). Vous devez automatiser entièrement la configuration des postes `PC-1` et `PC-2` afin qu'ils obtiennent de `R1` (`192.0.2.1/24`) non seulement leur adresse IP et passerelle, mais aussi le serveur DNS permettant de joindre `SRV` (`192.0.2.10/24`) par nom.

Votre mission consiste à :

1. Configurer les trunks et ports d'accès du VLAN 10 sur `SW1` et `SW2`, ainsi que la sous-interface `FastEthernet0/0.10` sur `R1`.
2. Mettre en place sur `R1` le pool DHCP `BUREAU` (exclusions, DNS `192.0.2.1`, domaine `lab.test`) et le service DNS (`srv.lab.test`, `www.lab.test`).
3. Vérifier que `PC-1` et `PC-2` reçoivent leurs paramètres complets et résolvent les noms sans réglage manuel.
4. Contrôler les baux DHCP sur `R1` et tester l'ajout d'un nouvel enregistrement (`imprimante.lab.test`).

## Topologie

```text
PC-2 ──(e0/2)── SW1 ──(e0/0)── (f0/0) R1
                 (g1/0)
                    │
                 (e0/0)
                   SW2 ──(e0/1)── PC-1
                    └────(e0/2)── SRV
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0.10 | `192.0.2.1/24` (passerelle, DHCP et DNS) |
| SRV | e0 | `192.0.2.10/24` (fixe) |
| PC-1, PC-2 | e0 | DHCP |

Pool distribué : `192.0.2.100` à `192.0.2.149`. Noms DNS : `srv.lab.test` et `www.lab.test` vers `192.0.2.10`.

## Prérequis

[Lab 02](lab-02-junior-routeur-client-dns.md) et [DHCP, lab 04](../05-DHCP/lab-04-intermediaire-dhcp-deux-vlan.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
exit
interface range Ethernet0/0 - 1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
exit
interface Ethernet0/2
 description PC-2
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown
end
write memory
```

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

### SW2

```text
enable
configure terminal
hostname SW2
vlan 10
 name BUREAU
exit
interface Ethernet0/0
 description TRUNK-VERS-SW1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
exit
interface range Ethernet0/1 - 2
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
ip domain-name lab.test
interface FastEthernet0/0
 no shutdown
exit
interface FastEthernet0/0.10
 description PASSERELLE-BUREAU
 encapsulation dot1Q 10
 ip address 192.0.2.1 255.255.255.0
exit
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp excluded-address 192.0.2.150 192.0.2.254
ip dhcp pool BUREAU
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
 dns-server 192.0.2.1
 domain-name lab.test
 lease 0 2
exit
ip dns server
ip host srv.lab.test 192.0.2.10
ip host www.lab.test 192.0.2.10
end
write memory
```

### SRV, PC-1, PC-2

```text
SRV> ip 192.0.2.10/24 192.0.2.1
SRV> save
PC-1> ip dhcp
PC-2> ip dhcp
```

## Vérification

1. `PC-1> show ip` : adresse `192.0.2.100` ou `.101`, passerelle `192.0.2.1`, DNS `192.0.2.1`, domaine `lab.test`.
2. `PC-1> ping srv.lab.test -c 2` : le nom est résolu sans que tu aies configuré le DNS sur le PC.
3. `PC-2> ping www.lab.test -c 2` : même adresse.
4. Sur R1 : `show ip dhcp binding` : deux baux, aucun ne vaut `192.0.2.10`.

### Ajouter un nom

Sur R1 : `ip host imprimante.lab.test 192.0.2.20`. Sur PC-1 : `ping imprimante.lab.test -c 1` : le nom est résolu (l'adresse n'existe pas, donc pas de réponse au ping, mais la résolution réussit).

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Pas d'adresse | `show interfaces trunk` sur les deux switches (VLAN 10 autorisé ?), `show ip dhcp pool` sur R1. |
| Adresse reçue mais le nom ne se résout pas | `show ip` : la ligne DNS vaut-elle `192.0.2.1` ? `ip dns server` est-il actif sur R1 ? |
| Le nom se résout mais le ping échoue | Le serveur SRV est-il configuré en `192.0.2.10/24` ? |

**Suite : [lab 04](lab-04-avance-depannage-dns.md).**
