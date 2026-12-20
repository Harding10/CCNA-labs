# Projets — 4 réseaux complets

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-INDEX-7C3AED?style=for-the-badge" alt="Type index">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

Ici, plus de notion isolée : tu construis un réseau d'agence de A à Z en réutilisant ce que tu as appris dans les autres dossiers. Chaque projet donne le cahier des charges, la configuration complète à recopier, puis une liste de tests pour prouver que tout fonctionne.

## Ordre conseillé

Les projets se **suivent** : chacun part de la maquette du précédent.

| Projet | Niveau | Ce que tu construis | Notions réutilisées |
|---|---|---|---|
| [01 — Le réseau de l'agence](projet-01-avance-reseau-agence.md) | Avancé | 2 VLAN, 2 switches, DHCP, DNS, passerelle | VLAN, Trunk, Inter-VLAN, DHCP, DNS |
| [02 — L'agence accède à Internet](projet-02-avance-acces-internet.md) | Avancé | Siège, OSPF, route par défaut, PAT | OSPF, NAT-PAT, Routage statique |
| [03 — Sécuriser l'agence](projet-03-avance-securiser-agence.md) | Avancé | ACL, SSH, Port Security, DHCP Snooping | ACL, SSH-AAA, Securite-switch |
| [04 — L'agence en double pile IPv4 et IPv6](projet-04-avance-double-pile-ipv6.md) | Avancé | IPv6 en plus de l'IPv4 | IPv6 |

## Comment travailler

1. Lis le **cahier des charges** et essaie de construire seul, sans regarder la configuration.
2. Compare avec la **solution** ; chaque différence mérite une explication.
3. Déroule la **liste de tests** : un projet n'est terminé que quand tous les tests passent.
4. Sauvegarde ta maquette GNS3 (`File`, `Save project`) : le projet suivant la réutilise.

## Plateforme

GNS3 : IOSv, IOSvL2, VPCS. Les projets 03 et 04 demandent que ton image de switch gère DHCP Snooping et IPv6 ; sinon, passe ces étapes et note-le.

## Recommencer

Arrête les nœuds sans sauvegarder, ou sur chaque équipement : `erase startup-config` puis `reload`.
