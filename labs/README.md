# Parcours complet de labs CCNA 200-301

Ce parcours propose des exercices progressifs couvrant les six domaines du
programme CCNA 200-301 : fondamentaux des réseaux, accès réseau, connectivité
IP, services IP, sécurité et automatisation.

Chaque fiche précise le niveau de difficulté, une durée indicative, un
scénario, les prérequis, les consignes détaillées et une correction. Les
laboratoires sont conçus pour Packet Tracer ou GNS3 selon les fonctions et les
images IOS disponibles. Vérifiez les commandes sur votre équipement : les
syntaxes et fonctions peuvent varier selon le modèle et la version IOS.

## Ordre conseillé

1. [Fondamentaux des réseaux](./01-fondamentaux/README.md)
2. [Accès réseau](./02-acces-reseau/README.md)
3. [Connectivité IP](./03-connectivite-ip/README.md)
4. [Services IP](./04-services-ip/README.md)
5. [Fondamentaux de la sécurité](./05-securite/README.md)
6. [Automatisation et programmabilité](./06-automatisation/README.md)

## Méthode de travail

Pour chaque lab :

1. Dessiner ou ouvrir la topologie et relever les interfaces réellement
   disponibles.
2. Préparer le plan d’adressage et les objectifs avant de configurer.
3. Réaliser les tâches sans recopier une solution.
4. Vérifier le résultat avec les commandes `show`, des tests de connectivité
   ou les outils demandés dans la fiche.
5. Comparer avec la correction après une première tentative ; noter les
   erreurs rencontrées, leur cause et leur correction.

Les laboratoires sont des exercices isolés. N’appliquez pas les tâches de
sécurité ou de filtrage à un réseau de production.

## Couverture des thèmes

- **Fondamentaux** : composants réseau, topologies, modèles, TCP/UDP, câblage,
  IPv4, sous-réseaux, IPv6, outils de poste client, sans-fil, virtualisation
  et cloud.
- **Accès réseau** : commutation, apprentissage MAC, VLAN, trunks, routage
  inter-VLAN, découverte de voisins, EtherChannel, STP/RSTP, WLAN et accès de
  gestion.
- **Connectivité IP** : tables de routage, routes statiques et par défaut,
  OSPFv2, routage IPv6 et redondance de passerelle.
- **Services IP** : DHCP, DNS, NTP, SNMP, syslog, QoS, NAT/PAT, SSH, TFTP et
  FTP.
- **Sécurité** : menaces et mesures de mitigation, contrôle d’accès aux
  équipements, AAA, ACL, sécurité de couche 2, VPN et sécurisation du Wi-Fi.
- **Automatisation** : réseaux pilotés par contrôleur, API REST, JSON,
  automatisation de configuration, télémétrie et notions d’IA/ML.
