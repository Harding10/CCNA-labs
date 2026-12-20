**Niveau de difficulté : Junior**

# Découvrir les voisins avec LLDP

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

S1 Gi0/1-S2 Gi0/1, lien isolé; IP management facultatives 192.0.2.1/.2.

## Configuration de départ

Sur appareils compatibles `lldp run`; conserver transmit/receive actifs sur le lien du lab.

## Manipulations

1. Lire voisinage initial.
2. Activer LLDP, attendre annonce, afficher `show lldp neighbors` et `show lldp neighbors detail`.
3. Comparer chassis ID, port, capacités et TTL des deux côtés.
4. Arrêter/rétablir LLDP uniquement sur le lien lab si supporté.

## Vérification et résultats attendus

Chaque équipement voit le pair et bon port; détails concordants. Syntaxe varie selon IOS.

## Livrable

Table de voisinage des deux côtés et note sur informations LLDP exposées.

## Atelier pratique GNS3 — Découvrir les voisins avec LLDP


**Scénario :** Documentez un lien direct entre deux équipements Cisco/IOSv avant d’ajouter d’autres segments.

### Topologie et mise en place

1. Ajoutez `R1 (IOSv) — SW1 (IOSvL2)` sur `Gi0/0`; lancez les consoles et repérez les interfaces avec `show ip interface brief` / `show interfaces status`.
2. Activez le protocole étudié et assurez-vous que les annonces ne sont pas désactivées sur ce lien.

### Configuration IOS / VPCS

```ios
R1(config)# lldp run
SW1(config)# lldp run
```

`show lldp neighbors` doit afficher le voisin sur l’interface connectée; `show lldp neighbors detail` fournit les identifiants si l’image l’implémente.

### Dépannage et remise à zéro

Dépannage : même lien actif, commandes globales/port non désactivées, puis attendez quelques secondes et vérifiez `show interfaces`. Désactivez l’annonce avec `no lldp run` ou `no cdp run` si la maquette le nécessite.
