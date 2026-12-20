# Référentiel de préparation CCNA 200-301 v2.0

Cette carte organise le dépôt selon le blueprint Cisco **Implementing and
Administering Cisco Solutions (200-301 CCNA) v2.0**, édition 2026, fourni par
Cisco Systems, Inc. Elle reprend ses cinq domaines et leurs pondérations. Les
liens indiquent où étudier les notions dans ce dépôt; ils ne constituent pas
une validation officielle ni une preuve que chaque lab a été exécuté sur IOS.

| Domaine du blueprint | Pondération |
|---|---:|
| 1. Infrastructure et connectivité réseau | 25 % |
| 2. Commutation et accès réseau | 25 % |
| 3. Routage IP | 20 % |
| 4. Services réseau et sécurité | 20 % |
| 5. IA, opérations et gestion réseau | 10 % |

## 1. Infrastructure et connectivité réseau — 25 %

| Objectifs | Parcours du dépôt |
|---|---|
| **1.1** Diagnostic des interfaces et câbles cuivre/fibre : erreurs, duplex, vitesse, distance, signal, brochage et types de câbles | [Câblage et interfaces](./01-FONDAMENTAUX_ET_CONNECTIVITE/03-CABLAGE_ET_INTERFACES/) |
| **1.2** Rôle des hyperviseurs, machines virtuelles et conteneurs | [Virtualisation et conteneurs](./01-FONDAMENTAUX_ET_CONNECTIVITE/09-VIRTUALISATION_ET_CONTENEURS/) |
| **1.3** Dépannage de la configuration, de l’attribution et du subnetting IPv4 public/privé | [IPv4 et subnetting](./01-FONDAMENTAUX_ET_CONNECTIVITE/05-IPV4_ET_SUBNETTING/) |
| **1.4** Dépannage de l’adressage, de l’attribution et des préfixes IPv6 unicast / Modified EUI-64 | [IPv6](./09-IPV6/) |
| **1.5** Principes Wi-Fi : bandes, canaux, RF, protocoles de sécurité et interférences | [Fondements Wi-Fi](./07-WIFI_ET_INFRASTRUCTURES_MODERNES/01-FONDEMENTS_WIFI/) |
| **1.6** Dépannage de clients filaires et sans fil sous Windows, macOS et Linux : IP, portée réseau et sécurité Wi-Fi | [Clients Wi-Fi et filaires](./07-WIFI_ET_INFRASTRUCTURES_MODERNES/03-CLIENTS_WIFI_ET_FILAIRES/) |
| **1.7** Dépannage du client, serveur et relais DHCPv4 sur IOS | [DHCPv4](./04-SERVICES_RESEAU/01-DHCPV4/) |

## 2. Commutation et accès réseau — 25 %

| Objectifs | Parcours du dépôt |
|---|---|
| **2.1** Connectivité switch-switch et switch-routeur : interfaces L2/L3, trunks 802.1Q, EtherChannel/LACP et SVI | [Commutation et accès réseau](./02-COMMUTATION_ET_ACCES_RESEAU/) |
| **2.2** Attributs des ports d’accès pour ordinateurs, imprimantes, IoT, AP autonomes/contrôlés, téléphones VoIP, hôtes virtualisés et appliances | [Équipements terminaux](./02-COMMUTATION_ET_ACCES_RESEAU/08-ACCES_ET_EQUIPEMENTS_TERMINAUX/) |
| **2.3** Validation de la documentation avec CDP et LLDP | [Découverte des voisins](./02-COMMUTATION_ET_ACCES_RESEAU/09-DECOUVERTE_DES_VOISINS/) et [documentation réseau](./06-EXPLOITATION_ET_SUPERVISION/05-DOCUMENTATION_RESEAU/) |
| **2.4** Dépannage L2/L3 et fonctionnement des équipements avec `show`, journaux, ping, ping étendu, traceroute et captures | [Commandes de diagnostic](./06-EXPLOITATION_ET_SUPERVISION/01-COMMANDES_DE_DIAGNOSTIC/) et [captures et analyse](./06-EXPLOITATION_ET_SUPERVISION/02-CAPTURES_ET_ANALYSE_RESEAU/) |
| **2.5** Rapid PVST+ : rôles/états des ports, root bridge, PortFast, Root Guard, Loop Guard et BPDU Guard | [STP et Rapid PVST](./02-COMMUTATION_ET_ACCES_RESEAU/07-STP_ET_RAPID_PVST/) |

## 3. Routage IP — 20 %

| Objectifs | Parcours du dépôt |
|---|---|
| **3.1** Interprétation de la table de routage : protocole, préfixe/masque, next-hop, distance administrative, métrique et route par défaut | [Table de routage](./03-ROUTAGE_IPV4/02-TABLE_DE_ROUTAGE/) |
| **3.2** Dépannage des routes statiques IPv4/IPv6 : route par défaut, réseau, hôte et route flottante | [Routage statique IPv4](./03-ROUTAGE_IPV4/03-ROUTAGE_STATIQUE/) et [routage statique IPv6](./09-IPV6/03-ROUTAGE_STATIQUE_IPV6/) |
| **3.3** Configuration OSPFv2 IPv4 et OSPFv3 IPv6 à zone unique : adjacences, point-à-point, broadcast/DR-BDR et router ID | [OSPFv2](./03-ROUTAGE_IPV4/04-OSPFV2/) et [OSPFv3](./09-IPV6/04-OSPFV3/) |
| **3.4** Interprétation de l’état opérationnel de HSRP et VRRP | [Redondance de passerelle](./03-ROUTAGE_IPV4/05-REDONDANCE_DE_PASSERELLE/) |

## 4. Services réseau et sécurité — 20 %

| Objectifs | Parcours du dépôt |
|---|---|
| **4.1** Comptes locaux et équipement comme client AAA TACACS+/RADIUS pour l’administration | [Authentification et AAA](./05-SECURITE_RESEAU/03-AUTHENTIFICATION_ET_AAA/) |
| **4.2** Gestion des fichiers de configuration et logiciels par SFTP/SCP | [Transfert sécurisé](./05-SECURITE_RESEAU/05-TRANSFERT_SECURISÉ/) |
| **4.3** Configuration NAT/PAT sur routeurs IOS XE | [NAT et PAT](./04-SERVICES_RESEAU/03-NAT_ET_PAT/) |
| **4.4** Diagnostic DNS des enregistrements A, AAAA, CNAME, MX, NS et PTR pour l’accès par nom | [DNS](./04-SERVICES_RESEAU/02-DNS/) |
| **4.5** VPN IPsec d’accès distant et site-à-site : protocoles et modes de transport | [VPN IPsec](./05-SECURITE_RESEAU/06-VPN_IPSEC/) |
| **4.6** ACL IPv4 standard/étendues, numérotées et nommées | [ACL IPv4](./05-SECURITE_RESEAU/01-ACL_IPV4/) |
| **4.7** Sécurité L2 : DHCP Snooping, Dynamic ARP Inspection, Storm Control, RA Guard et Port Security | [Sécurité Layer 2](./05-SECURITE_RESEAU/02-SECURITE_LAYER_2/) et [sécurité IPv6 / RA Guard](./09-IPV6/05-SECURITE_IPV6/) |

## 5. IA, opérations et gestion réseau — 10 %

| Objectifs | Parcours du dépôt |
|---|---|
| **5.1** Rôle de l’IA agentique dans les opérations réseau et évaluation critique de ses recommandations | [IA agentique](./08-AUTOMATISATION_ET_IA/05-IA_AGENTIQUE/) et [évaluation d’une recommandation IA sur preuves](./08-AUTOMATISATION_ET_IA/04-IA_GENERATIVE/01-role-dans-operations-reseau--01-assistant-de-diagnostic-humain.md) |
| **5.2** Choix d’un prompt pour les opérations réseau : classification des données, format de sortie, persona et instructions | [IA générative et prompts](./08-AUTOMATISATION_ET_IA/04-IA_GENERATIVE/) |
| **5.3** Gestion device-based, cloud-based, controller-based, automation-based et Infrastructure as Code | [Modes de gestion réseau](./08-AUTOMATISATION_ET_IA/01-MODES_DE_GESTION_RESEAU/) et [Infrastructure as Code](./08-AUTOMATISATION_ET_IA/02-INFRASTRUCTURE_AS_CODE/) |
| **5.4** Fonction de SNMP dans les opérations réseau | [SNMP](./06-EXPLOITATION_ET_SUPERVISION/03-SNMP/) |
| **5.5** Utilisation d’Ansible pour exécuter des commandes | [Ansible, dont commande `show` contre IOSv dans GNS3](./08-AUTOMATISATION_ET_IA/03-ANSIBLE/) |
| **5.6** Interprétation des messages Syslog, niveaux de sévérité et facilities | [Syslog](./06-EXPLOITATION_ET_SUPERVISION/04-SYSLOG/) |

## Comment utiliser cette carte

1. Révisez les sous-thèmes référencés dans chaque domaine.
2. Réalisez les énoncés avant d’ouvrir les corrigés; privilégiez les labs de
   dépannage et les preuves observables.
3. Vérifiez que vous pouvez expliquer les sorties et justifier chaque
   diagnostic, plutôt que seulement recopier une configuration.
4. Utilisez les liens du [parcours de laboratoires](./README.md) et le
   [suivi de progression](./SUIVI_DE_PROGRESSION.md) pour planifier les révisions.

La présence d’un thème ou d’une fiche dans cette carte indique une ressource de
révision dans le dépôt, pas une couverture exhaustive de toutes les variantes
possibles de l’examen. Vérifiez les objectifs et versions en vigueur sur les
ressources Cisco avant l’examen. Les labs Cisco/GNS3 restent des maquettes :
leur résultat dépend des images et fonctionnalités disponibles.
