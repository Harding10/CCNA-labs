**Niveau de difficulté : Junior**

# Analyser les étapes de transmission d’une trame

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

S1 Fa0/1-PC-A 198.51.100.10/24 et Fa0/2-PC-B .20/24, VLAN 1; Packet Tracer Simulation Mode conseillé.

## Configuration de départ

Ports access VLAN 1; aucune IP sur le switch requise.

## Manipulations

1. Vider caches ARP et table MAC.
2. Filtrer ARP/ICMP et pinguer PC-B depuis PC-A.
3. Relever broadcast ARP, réponse ARP unicast et trames ICMP.
4. Répéter sans purge; comparer.
5. Pinguer une IP inutilisée du sous-réseau et repérer les ARP sans réponse.

## Vérification et résultats attendus

La première résolution ARP est un broadcast Ethernet; échanges suivants unicast si MAC connue. Aucune réponse ARP pour l’IP inexistante.

## Livrable

Séquence annotée (type, MAC source/destination, broadcast/unicast, décision) et conclusion.

## Atelier pratique GNS3 — Analyser les étapes de transmission d’une trame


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
