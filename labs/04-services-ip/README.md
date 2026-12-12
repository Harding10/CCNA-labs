# 4 — Labs pratiques : services IP

Cette séquence se fait dans Packet Tracer ou GNS3, sans connexion à un réseau réel. Chaque fiche contient une topologie, une configuration reproductible, des manipulations et des vérifications. Aucune synthèse théorique ou aucun rapport n'est demandé.

## Ordre et prérequis

| Ordre | Lab | Durée | Pré requis |
|---|---|---:|---|
| 1 | [DHCP et DNS](./01-dhcp-dns.md) | 45–60 min | Adressage IPv4, routeur et client |
| 2 | [NAT/PAT](./02-nat-pat.md) | 45–60 min | Deux réseaux IPv4, routes |
| 3 | [NTP, syslog et SNMP](./03-ntp-syslog-snmp.md) | 60–90 min | Connectivité IPv4, accès CLI |
| 4 | [QoS](./04-qos.md) | 60–90 min | IPv4, interface de sortie, `iperf3` |
| 5 | [SSH et transfert de fichiers](./05-acces-distant-fichiers.md) | 60–75 min | CLI, SSH, ACL |

### Environnement commun

- **Packet Tracer :** utiliser les éléments Cisco et services intégrés décrits dans chaque fiche. Les versions n'implémentent pas toujours toutes les commandes.
- **GNS3 :** utiliser une image IOS légalement obtenue; un serveur Linux ou une VM Linux fournit les services non disponibles sur l'image.
- Les IP de ces labs sont des adresses réservées aux exemples ou aux réseaux privés. Ne connectez pas ces topologies à un LAN d'entreprise ou à Internet.
- Pour la variante Linux : une VM Debian/Ubuntu à deux interfaces au besoin, accès administrateur local et outils indiqués dans la fiche. Installer uniquement ce qui manque. Ne publiez aucun secret, configuration réelle ou donnée de votre réseau.

## Vérification de fin de séquence

Refaire les cinq labs depuis une topologie vierge. Pour chacun, les commandes/tests de la section **Critères de réussite** doivent réussir; si une fonction n'est pas prise en charge par l'image Packet Tracer/IOS, refaire l'étape avec la variante locale indiquée et conserver les résultats de tests dans l'environnement de travail.
