**Niveau de difficulté : Junior**

# Configurer un SVI de gestion

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Objectifs pédagogiques

Réaliser les opérations propres à la notion de ce dossier, expliquer les décisions de commutation/routage et interpréter les preuves observées.

## Prérequis et sécurité

Connaître Ethernet, IPv4 et la navigation IOS utiles au thème. Travailler exclusivement dans Packet Tracer, GNS3 ou une maquette isolée; ne pas relier l’exercice à Internet ou à un réseau de production. Les noms d’interfaces et certaines commandes varient selon le modèle; vérifier leur disponibilité avant usage.

## Topologie et adressage

S1; PC admin Fa0/1 VLAN 99, 192.0.2.10/24; SVI 192.0.2.2/24; passerelle facultative .1.

## Configuration de départ

Créer VLAN 99; Fa0/1 access VLAN 99; `interface vlan 99`, `ip address 192.0.2.2 255.255.255.0`, `no shutdown`; switch L2: `ip default-gateway 192.0.2.1` si routeur présent.

## Manipulations

1. Configurer PC et port.
2. Activer SVI.
3. Vérifier `show ip interface brief` et `show vlan brief`.
4. Pinguer le SVI.
5. Noter que SVI peut rester down si aucun port actif n’appartient au VLAN.

## Vérification et résultats attendus

SVI up/up dès que VLAN existe avec un port actif; PC atteint l’adresse de gestion. SVI d’un switch L2 ne fait pas de routage.

## Livrable

Config SVI, sortie show, test et explication de la condition up/up.

## Atelier pratique GNS3 — Configurer un SVI de gestion


**Scénario :** Deux équipes sur VLAN 10 et 20 utilisent les SVI du switch comme passerelles et doivent communiquer par routage L3.

### Topologie et mise en place

1. Ajoutez `PC-A — SW1 (IOSvL2) — PC-B`; ports PC sur `Gi0/0`/`Gi0/1`, créez VLANs 10/20.
2. Attribuez PC-A `192.0.2.10/24 192.0.2.1` et PC-B `198.51.100.10/24 198.51.100.1` dans VPCS.

### Configuration IOS / VPCS

```ios
SW1(config)# vlan 10
SW1(config-vlan)# exit
SW1(config)# vlan 20
SW1(config-vlan)# exit
SW1(config)# interface gi0/0
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 10
SW1(config)# interface gi0/1
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 20
SW1(config)# ip routing
SW1(config)# interface vlan 10
SW1(config-if)# ip address 192.0.2.1 255.255.255.0
SW1(config-if)# no shutdown
SW1(config)# interface vlan 20
SW1(config-if)# ip address 198.51.100.1 255.255.255.0
SW1(config-if)# no shutdown
```

`show ip interface brief` doit montrer SVI up/up (chaque VLAN a un port actif); `show ip route connected` liste deux réseaux. Les deux VPCS pinguent passerelle puis l’autre poste.

### Dépannage et remise à zéro

Dépannage : vérifiez VLAN/ports, SVI up/up, `ip routing` et IP VPCS. SVI reste down si aucun port actif dans ce VLAN. Restaurez le projet ou supprimez les SVI/VLANs créés.
