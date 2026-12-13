# Feuille de route CCNA

Le parcours commence par un ping simple, puis développe les compétences dans
l'ordre des domaines réseau. Chaque dossier détaille les sous-notions et
accueille des labs de découverte, de configuration et de dépannage.

## Ordre conseillé

1. [Fondamentaux et connectivité](./01-FONDAMENTAUX_ET_CONNECTIVITE/) — commencez par le [ping local](./01-FONDAMENTAUX_ET_CONNECTIVITE/07-ARP_ET_ICMP/04-ping--01-ping-local.md), puis passerelle, ARP/ICMP, IPv4, DHCP et architecture réseau.
2. [Commutation et accès réseau](./02-COMMUTATION_ET_ACCES_RESEAU/) — MAC, VLAN, trunks, VTP, SVI, routage inter-VLAN, EtherChannel, STP et CDP/LLDP.
3. [Routage IPv4](./03-ROUTAGE_IPV4/) — lecture des routes, routes statiques, OSPFv2 puis redondance de passerelle.
4. [Services réseau](./04-SERVICES_RESEAU/) — DHCPv4, DNS, puis NAT/PAT.
5. [Sécurité réseau](./05-SECURITE_RESEAU/) — ACL, sécurité de couche 2, AAA, accès sécurisé et VPN.
6. [Exploitation et supervision](./06-EXPLOITATION_ET_SUPERVISION/) — commandes de diagnostic, captures, supervision et documentation.
7. [Wi-Fi et infrastructures modernes](./07-WIFI_ET_INFRASTRUCTURES_MODERNES/) — fondements radio, architecture, clients et connectivité.
8. [Automatisation et IA](./08-AUTOMATISATION_ET_IA/) — modes de gestion, Infrastructure as Code, Ansible et notions d'IA.
9. [IPv6](./09-IPV6/) — fondamentaux, interfaces, routage statique, OSPFv3, sécurité et extensions.

## Méthode pour chaque notion

1. Lire l'objectif et vérifier les prérequis du lab.
2. Dessiner ou ouvrir la topologie et relever les interfaces réellement disponibles.
3. Tenter la configuration sans recopier la correction.
4. Vérifier avec les commandes `show`, `ping`, `traceroute` ou une capture.
5. Si le lab le prévoit, injecter une panne uniquement dans la maquette, la diagnostiquer et la corriger.
6. Noter les résultats et remettre l'environnement dans son état initial.

Les dossiers `10-LABORATOIRES` et leurs équivalents regroupent les emplacements
communs pour les énoncés/corrigés intégrateurs. Les fiches spécifiques restent
rangées dans leurs sous-notions.
