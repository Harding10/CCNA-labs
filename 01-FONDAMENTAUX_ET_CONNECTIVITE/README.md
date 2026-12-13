# Fondamentaux et connectivité

[Retour au parcours CCNA](../README.md)

Ce domaine apprend à comprendre puis dépanner la connexion d'un poste, du câble
jusqu'au réseau distant. Il est placé en premier dans le dépôt parce qu'il
présente les bases nécessaires aux domaines suivants.

**Tu peux commencer ici.** Le premier dossier numéroté n'est pas forcément le
premier exercice à faire : suis l'ordre d'apprentissage ci-dessous.

### Les dossiers et les labs, c'est quoi ?

- Ce dossier `01-FONDAMENTAUX_ET_CONNECTIVITE` est un **grand domaine** du
  parcours CCNA.
- Les dossiers `01-...`, `02-...`, etc. à l'intérieur sont des **thèmes** :
  par exemple Ethernet, câblage ou IPv4. Leur numéro sert à les ranger, ce n'est
  pas toujours l'ordre exact des exercices.
- Un **lab** est une fiche pratique à réaliser dans un thème. Ouvre le README
  du thème pour trouver ses labs; commence par l'énoncé et consulte la
  correction après ton essai.
- Le dossier `10-LABORATOIRES` contient un **lab intégrateur** avec son énoncé
  et sa correction. Il est à faire après les premières notions, pas avant
  d'avoir appris les bases.

## Parcours conseillé

1. **Commence par faire un ping** — réalise le lab [Premier ping local](./07-ARP_ET_ICMP/04-ping--01-ping-local.md). C'est une première expérience courte : deux postes du même réseau communiquent.
2. **Comprends ce que tu as observé** — étudie les [modèles réseau](./01-MODELES_ET_ARCHITECTURE_RESEAU/) et [Ethernet/MAC](./02-ETHERNET_ET_ADRESSAGE_MAC/), puis reviens au thème [ARP et ICMP](./07-ARP_ET_ICMP/).
3. **Vérifie les équipements et les liens** — parcours [câbles, connecteurs et interfaces](./03-CABLAGE_ET_INTERFACES/) et [interfaces Cisco](./04-INTERFACES_CISCO/).
4. **Travaille l'adressage** — étudie [IPv4 et subnetting](./05-IPV4_ET_SUBNETTING/) : adresse, masque et sous-réseau.
5. **Passe du réseau local au réseau distant** — fais les labs de [passerelle et connectivité](./06-PASSERELLE_ET_CONNECTIVITE/) pour comprendre le rôle du routeur.
6. **Automatise l'adressage des postes** — étudie [client, serveur et relais DHCPv4](./08-DHCPV4_ET_CONNECTIVITE_CLIENT/).
7. **Découvre les hôtes virtualisés** — termine par [hyperviseurs, machines virtuelles et conteneurs](./09-VIRTUALISATION_ET_CONTENEURS/).

À chaque étape : ouvre le README du thème, choisis un lab, réalise son énoncé,
note les résultats puis consulte le corrigé. Les dossiers donnent accès aux
fiches; tu n'as pas besoin de faire tous les labs d'un thème avant de poursuivre.

## Laboratoire intégrateur

Quand les bases sont acquises, réalise le [lab intégrateur « Premier ping et
adressage IPv4 »](./10-LABORATOIRES/ENONCES/01-premier-ping-et-adressage-ipv4.md),
puis compare ton travail à sa [correction](./10-LABORATOIRES/CORRECTIONS/01-premier-ping-et-adressage-ipv4.md).
Il est différent du lab de découverte « Premier ping local » : celui-ci te fait
observer une connexion simple; le lab intégrateur te demande de suivre un
énoncé plus complet et de justifier tes résultats.

## Tous les sous-thèmes

- [01 — Modèles et architecture réseau](./01-MODELES_ET_ARCHITECTURE_RESEAU/)
- [02 — Ethernet et adressage MAC](./02-ETHERNET_ET_ADRESSAGE_MAC/)
- [03 — Câblage et interfaces](./03-CABLAGE_ET_INTERFACES/)
- [04 — Interfaces Cisco](./04-INTERFACES_CISCO/)
- [05 — IPv4 et subnetting](./05-IPV4_ET_SUBNETTING/)
- [06 — Passerelle et connectivité](./06-PASSERELLE_ET_CONNECTIVITE/)
- [07 — ARP et ICMP](./07-ARP_ET_ICMP/)
- [08 — DHCPv4 et connectivité client](./08-DHCPV4_ET_CONNECTIVITE_CLIENT/)
- [09 — Virtualisation et conteneurs](./09-VIRTUALISATION_ET_CONTENEURS/)
- [10 — Laboratoire intégrateur](./10-LABORATOIRES/)
