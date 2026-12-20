**Niveau de difficulté : Junior**

# Valider un schéma réseau par découverte de voisins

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

Schéma attendu: S1 Gi0/1-S2 Gi0/2 trunk VLAN 10/20; S1 Fa0/5 PC VLAN 10; S2 Fa0/5 AP VLAN 20; écart contrôlé facultatif.

## Configuration de départ

Lecture seule: `show cdp neighbors detail`, `show lldp neighbors detail`, `show interfaces status`, `show vlan brief`, `show interfaces trunk`.

## Manipulations

1. Horodater schéma attendu.
2. Collecter voisinages CDP/LLDP.
3. Vérifier ports, état, VLAN et trunk.
4. Enregistrer chaque écart avec preuve/action proposée; pas de changement sans approbation.
5. Ne pas partager informations de voisinage hors lab.

## Vérification et résultats attendus

Chaque lien corroboré; absence de voisin seule ne prouve pas câble débranché (protocoles peuvent être désactivés).

## Livrable

Schéma constaté, tableau écart/preuve/action et extrait sans données sensibles.

## Atelier pratique GNS3 — Valider un schéma réseau par découverte de voisins


**Scénario :** Documentez un lien direct entre deux équipements Cisco/IOSv avant d’ajouter d’autres segments.

### Topologie et mise en place

1. Ajoutez `R1 (IOSv) — SW1 (IOSvL2)` sur `Gi0/0`; lancez les consoles et repérez les interfaces avec `show ip interface brief` / `show interfaces status`.
2. Activez le protocole étudié et assurez-vous que les annonces ne sont pas désactivées sur ce lien.

### Configuration IOS / VPCS

```ios
R1(config)# cdp run
SW1(config)# cdp run
```

`show cdp neighbors` doit afficher le voisin et le port; `show cdp neighbors detail` expose les informations annoncées.

### Dépannage et remise à zéro

Dépannage : même lien actif, commandes globales/port non désactivées, puis attendez quelques secondes et vérifiez `show interfaces`. Désactivez l’annonce avec `no lldp run` ou `no cdp run` si la maquette le nécessite.
