# Feuille de route CCNA 200-301 v2.0

Cette feuille de route organise l’étude des dossiers du dépôt selon le
blueprint CCNA 200-301 v2.0 fourni par Cisco. Pour les objectifs numérotés et
leurs pondérations, consultez le [référentiel v2.0](./PROGRAMME_OFFICIEL_CCNA_V2.md).
Le parcours commence par un ping simple, puis développe les compétences et
les exercices de dépannage.

## Ordre conseillé

1. [Fondamentaux et connectivité](./01-FONDAMENTAUX_ET_CONNECTIVITE/) — commencez par le [ping local](./01-FONDAMENTAUX_ET_CONNECTIVITE/07-ARP_ET_ICMP/04-ping--01-ping-local.md), puis étudiez interfaces/câblage, IPv4, IPv6, virtualisation, DHCP et principes Wi-Fi.
2. [Commutation et accès réseau](./02-COMMUTATION_ET_ACCES_RESEAU/) — MAC, VLAN, trunks, SVI, routage inter-VLAN, EtherChannel/LACP, Rapid PVST+, équipements terminaux, PoE et CDP/LLDP. VTP est conservé comme complément de culture réseau, pas comme objectif central du blueprint v2.0 fourni.
3. [Routage IPv4](./03-ROUTAGE_IPV4/) et [IPv6](./09-IPV6/) — interprétez les tables, dépannez les routes statiques IPv4/IPv6, étudiez OSPFv2/OSPFv3 et interprétez HSRP/VRRP.
4. [Services réseau](./04-SERVICES_RESEAU/) — DHCPv4, diagnostic DNS et NAT/PAT.
5. [Sécurité réseau](./05-SECURITE_RESEAU/) — ACL, sécurité Layer 2, AAA, transferts sécurisés, VPN IPsec et RA Guard IPv6.
6. [Wi-Fi et infrastructures modernes](./07-WIFI_ET_INFRASTRUCTURES_MODERNES/) — radio, sécurité Wi-Fi, architecture AP et dépannage de clients filaires/sans fil.
7. [Exploitation et supervision](./06-EXPLOITATION_ET_SUPERVISION/) — commandes de diagnostic, journaux, captures, SNMP, Syslog et documentation.
8. [Automatisation et IA](./08-AUTOMATISATION_ET_IA/) — approches de gestion, Infrastructure as Code, exécution de commandes avec Ansible, prompts et IA agentique.

## Méthode pour chaque notion

1. Lis seulement le rappel nécessaire et l'objectif; vérifie les prérequis.
2. Construis ou ouvres la topologie de labo et relève les interfaces réelles.
3. Suis l'exercice guidé en saisissant toi-même les commandes; ne commence pas
   par recopier la correction.
4. Vérifie le résultat avec `show`, `ping`, `traceroute` ou une capture, et
   note les preuves.
5. Si le lab prévoit une panne, introduis-la uniquement dans la maquette,
   diagnostique-la et corrige-la.
6. Compare ensuite avec la correction et remets l'environnement à l'état
   initial.

Les dossiers `10-LABORATOIRES` et leurs équivalents regroupent les emplacements
communs pour les énoncés/corrigés intégrateurs. Les fiches spécifiques restent
rangées dans leurs sous-notions. Suivez les objectifs au moyen du
[suivi de progression](./SUIVI_DE_PROGRESSION.md); cochez-les après avoir
réalisé les exercices et vérifié les résultats.
