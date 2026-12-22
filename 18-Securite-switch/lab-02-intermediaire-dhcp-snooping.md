# Lab 02 — DHCP Snooping : bloquer un faux serveur DHCP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCH-SECURITY-7C3AED?style=for-the-badge" alt="Domaine switch-security">
</div>

**Niveau : Intermédiaire**

## Objectif

Un employé branche un routeur qui distribue de fausses adresses et de fausses passerelles : tous les PC qui le choisissent sont détournés. DHCP Snooping n'accepte les réponses DHCP que depuis les ports de confiance.

## Scénario professionnel

Vous êtes administrateur réseau d'un campus où les postes PC-1 et PC-2 du VLAN 10 `BUREAU` obtiennent leurs paramètres IP depuis le routeur R1 (`192.0.2.1/24`) via le switch SW1.

Des utilisateurs signalent des pertes d'accès hors du LAN après avoir reçu une adresse et une passerelle inhabituelles. Un routeur non autorisé (R2) raccordé sur `e0/3` agit en faux serveur DHCP.

Votre mission consiste à :

1. Reproduire l'incident en renouvelant les baux sur PC-1 et PC-2 afin de constater les offres concurrentes de R1 et R2.
2. Activer DHCP Snooping sur le VLAN 10 de SW1 en ne déclarant que `e0/0` comme port de confiance et en désactivant l'option 82.
3. Renouveler les baux et vérifier que seul le vrai serveur R1 attribue les adresses.
4. Contrôler la table de liaisons (`binding`) et les statistiques de filtrage sur SW1.

## Topologie

La maquette commune du [README](README.md).

```text
PC-1 ──(e0/1)┐
PC-2 ──(e0/2)┤ SW1 ──(e0/0)──── (f0/0) R1  (vrai serveur DHCP)
R2   ──(e0/3)┘                    R2 = faux serveur DHCP
```

| Équipement | Interface | Adresse | Rôle |
|---|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` | Vrai serveur : distribue `.100` à `.149`, passerelle `192.0.2.1` |
| R2 | f0/0 | `192.0.2.2/24` | Faux serveur : distribue `.200` à `.220`, passerelle `192.0.2.254` |

## Prérequis

[Lab 01](lab-01-junior-port-security.md) et [DHCP, lab 01](../05-DHCP/lab-01-junior-dhcp-simple.md). Si `ip dhcp snooping` est refusé, ton image de switch ne le gère pas : ce lab n'est pas possible dessus.

## Configuration

### SW1 (avant la protection)

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
exit
interface range Ethernet0/0 - 3
 switchport mode access
 switchport access vlan 10
 no shutdown
exit
interface range Ethernet0/1 - 3
 spanning-tree portfast
end
write memory
```

### R1 (vrai serveur)

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp excluded-address 192.0.2.150 192.0.2.254
ip dhcp pool BUREAU
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
 dns-server 192.0.2.1
 lease 0 2
end
write memory
```

### R2 (faux serveur)

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 ip address 192.0.2.2 255.255.255.0
 no shutdown
exit
ip dhcp excluded-address 192.0.2.1 192.0.2.199
ip dhcp excluded-address 192.0.2.221 192.0.2.254
ip dhcp pool PIRATE
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.254
 dns-server 192.0.2.254
 lease 0 2
end
write memory
```

## Partie 1 — L'attaque

Sur PC-1 et PC-2, répète plusieurs fois :

```text
PC-1> ip dhcp -x
PC-1> ip dhcp
PC-1> show ip
```

Selon la rapidité des deux serveurs, un PC reçoit une adresse en `192.0.2.100` à `.149` (vrai serveur, passerelle `192.0.2.1`) ou en `192.0.2.200` à `.220` (faux serveur, passerelle `192.0.2.254`). `DHCP SERVER` dans `show ip` indique qui a répondu. Au bout de quelques essais, un PC se retrouve avec la **mauvaise passerelle** : il ne peut plus sortir du LAN.

## Partie 2 — La protection

Sur SW1 :

```text
configure terminal
ip dhcp snooping
ip dhcp snooping vlan 10
no ip dhcp snooping information option
interface Ethernet0/0
 ip dhcp snooping trust
end
write memory
```

- `ip dhcp snooping` et `vlan 10` : active la fonction pour le VLAN 10.
- `trust` : seul le port vers le vrai serveur est autorisé à envoyer des réponses DHCP. Tous les autres ports sont **non fiables** par défaut.
- `no ip dhcp snooping information option` : empêche le switch d'ajouter une option 82 que R1 refuserait.

Sur PC-1 et PC-2 : recommence `ip dhcp -x` puis `ip dhcp` une dizaine de fois.

## Vérification

1. À chaque essai, `show ip` donne une adresse en `192.0.2.100` à `.149`, avec `DHCP SERVER 192.0.2.1` et la passerelle `192.0.2.1`. Les offres de R2 sont jetées.
2. Sur SW1 : `show ip dhcp snooping`. Le snooping est activé pour le VLAN 10 ; `e0/0` figure comme `trusted`.
3. Sur SW1 : `show ip dhcp snooping binding`. Une ligne par PC : adresse MAC, adresse IP reçue, bail, VLAN 10, port. Cette table sert de base à la protection DAI (lab suivant).
4. Sur SW1 : `show ip dhcp snooping statistics` (selon l'image) : le nombre de paquets jetés augmente à chaque tentative du faux serveur.

## À retenir

- Ports de confiance : ceux qui mènent au **vrai serveur** ou vers un autre switch. Tout le reste est non fiable.
- Le snooping construit une **table de liaisons** (MAC, IP, port, VLAN), réutilisée par d'autres protections.
- Sur un port non fiable, un client peut demander une adresse, mais ne peut pas répondre à la place d'un serveur.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Plus personne n'obtient d'adresse | Le port vers R1 est-il en `ip dhcp snooping trust` ? L'option 82 est-elle désactivée ? |
| Le faux serveur répond encore | Le snooping est-il actif pour le **VLAN 10** (`show ip dhcp snooping`) ? |

**Suite : [lab 03](lab-03-intermediaire-dai.md).**
