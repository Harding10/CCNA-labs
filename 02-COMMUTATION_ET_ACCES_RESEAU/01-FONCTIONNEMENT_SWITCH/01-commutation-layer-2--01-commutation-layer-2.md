**Niveau de difficulté : Junior**

# Observer la commutation de trames en couche 2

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

S1 Fa0/1-PC-A, Fa0/2-PC-B, Fa0/24-S2; S2 Fa0/1-PC-C. VLAN 1; adresses 192.0.2.11-13/24, sans passerelle.

## Configuration de départ

Ports PC en access VLAN 1; aucun routage requis.

## Manipulations

1. Vider la table MAC dynamique et le cache ARP.
2. En Simulation, pinguer PC-B depuis PC-A; observer ARP puis ICMP.
3. Relever MAC source et consulter la table MAC.
4. Refaire le ping après apprentissage et comparer unicast/flooding.
5. Générer un broadcast et suivre son domaine.

## Vérification et résultats attendus

`show mac address-table dynamic` associe MAC aux ports; première résolution ARP diffusée dans le VLAN, unicast connu transmis vers le port appris.

## Livrable

Capture annotée des échanges, table MAC avant/après et explication du flooding initial.

## Atelier pratique GNS3 — Observer la commutation de trames en couche 2


**Scénario :** Deux postes du même VLAN échangent un ping; relevez la preuve concrète liée à l’apprentissage et la transmission Ethernet.

### Topologie et mise en place

1. Dans GNS3, ajoutez `PC-A (VPCS) — SW1 (IOSvL2) — PC-B (VPCS)`, câblez les VPCS sur `Gi0/0` et `Gi0/1` et vérifiez les noms réels avec `show interfaces status`.
2. Dans VPCS, saisissez `ip 192.0.2.10/24` et `ip 192.0.2.20/24`; lancez une capture GNS3 sur le lien seulement si vous devez analyser les champs d’une trame.

### Configuration IOS / VPCS

```ios
SW1# configure terminal
SW1(config)# interface range gi0/0 - 1
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 1
SW1(config-if-range)# no shutdown
SW1(config)# end
SW1# show mac address-table dynamic
```

PC-A `ping 192.0.2.20` reçoit des réponses; `show mac address-table dynamic` apprend les deux MAC sur les ports attendus. Une capture de lien GNS3 montre Ethernet/IP/ICMP selon les détails réellement disponibles.

### Dépannage et remise à zéro

Si le ping échoue, vérifiez `show interfaces status`, même VLAN, masque et table MAC. Fermez la capture, remettez les ports en VLAN initial et arrêtez la maquette; le switch virtuel ne simule pas les caractéristiques physiques du média.
