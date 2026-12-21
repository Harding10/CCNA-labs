# Labs CCNA — pratique, pas à pas

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/LABS-111-059669?style=for-the-badge" alt="111 labs">
  <img src="https://img.shields.io/badge/PLATEFORME-GNS3-0891B2?style=for-the-badge" alt="Plateforme GNS3">
</div>

Un dépôt de **labs réseau à recopier** pour préparer le CCNA (200-301, version 2.0). Chaque lab contient la configuration complète de **tous** les équipements, la liste des vérifications et, pour les plus avancés, des pannes à dépanner. Aucune théorie à lire : on configure, on teste, on comprend.

Ces labs **complètent** une préparation, ils ne la remplacent pas : voir [Programme-CCNA.md](Programme-CCNA.md) pour ce qui est couvert et ce qui ne l'est pas.

## Avant de commencer

| Il te faut | Détail |
|---|---|
| **GNS3** | Le simulateur utilisé par presque tous les labs |
| **Images Cisco pour GNS3** | Une image de routeur exposant `FastEthernet0/0` puis `GigabitEthernet1/0`, `GigabitEthernet2/0`, etc., et une image de switch compatible avec `Ethernet0/x`. Les images sont sous licence Cisco et ne sont **pas incluses** dans ce dépôt |
| **VPCS** | Les PC virtuels, intégrés à GNS3 |
| **Cisco Packet Tracer** | Seulement pour le lab Wi-Fi n° 1 (la radio n'est pas simulée dans GNS3) |
| Quelques labs | Une machine Linux avec des outils réseau (SNMP, Syslog, Ansible), reliée par le nœud NAT de GNS3 : c'est précisé dans le lab |

## Par où commencer

1. Installe GNS3 et importe les images Cisco dont les interfaces correspondent aux conventions ci-dessous.
2. Ouvre [01-Ping-ICMP](01-Ping-ICMP/README.md) et suis les dossiers **dans l'ordre**.
3. Dans chaque dossier, fais les labs dans l'ordre : Junior, puis Intermédiaire, puis Avancé.
4. Quand tu es à l'aise, passe aux [projets](28-Projets/README.md) qui assemblent plusieurs notions.

## Les dossiers

| Dossier | Notion | Labs |
|---|---|---|
| [01-Ping-ICMP](01-Ping-ICMP/) | Tester une connexion | 5 |
| [02-ARP](02-ARP/) | Adresses IP et MAC | 3 |
| [03-Switch-de-base](03-Switch-de-base/) | Configuration d'un switch, table MAC | 3 |
| [04-IPv4-Subnetting](04-IPv4-Subnetting/) | Masques, sous-réseaux, VLSM | 4 |
| [05-DHCP](05-DHCP/) | Adresses automatiques | 6 |
| [06-DNS](06-DNS/) | Noms de machines | 4 |
| [07-VLAN](07-VLAN/) | Séparer un réseau | 3 |
| [08-Trunk](08-Trunk/) | Plusieurs VLAN sur un câble | 4 |
| [09-Inter-VLAN](09-Inter-VLAN/) | Faire communiquer les VLAN | 4 |
| [10-EtherChannel](10-EtherChannel/) | Regrouper des câbles | 5 |
| [11-STP](11-STP/) | Éviter les boucles | 6 |
| [12-CDP-LLDP](12-CDP-LLDP/) | Découvrir ses voisins | 3 |
| [13-Routage-statique](13-Routage-statique/) | Routes écrites à la main | 5 |
| [14-OSPF](14-OSPF/) | Routage dynamique | 5 |
| [15-HSRP-VRRP](15-HSRP-VRRP/) | Passerelle redondante | 4 |
| [16-NAT-PAT](16-NAT-PAT/) | Sortir sur Internet | 4 |
| [17-ACL](17-ACL/) | Filtrer le trafic | 5 |
| [18-Securite-switch](18-Securite-switch/) | Protéger les ports | 5 |
| [19-SSH-AAA](19-SSH-AAA/) | Administrer en sécurité | 4 |
| [20-SFTP-SCP](20-SFTP-SCP/) | Copier des fichiers en sécurité | 2 |
| [21-VPN-IPsec](21-VPN-IPsec/) | Relier deux sites | 2 |
| [22-SNMP](22-SNMP/) | Superviser | 3 |
| [23-Syslog-NTP](23-Syslog-NTP/) | Journaux et heure | 3 |
| [24-WiFi](24-WiFi/) | Réseau sans fil | 2 |
| [25-IPv6](25-IPv6/) | Adresses de nouvelle génération | 6 |
| [26-Ansible](26-Ansible/) | Automatiser | 3 |
| [27-IA-reseau](27-IA-reseau/) | S'aider d'une IA sans danger | 2 |
| [28-Projets](28-Projets/) | Réseaux complets | 4 |
| [29-Bonus](29-Bonus/) | VTP et QoS | 2 |

Voir aussi : [Programme-CCNA.md](Programme-CCNA.md) (lien avec les objectifs de l'examen) et [Progression.md](Progression.md) (cocher ce que tu as fait).

## Les trois niveaux

Le niveau indique la **taille du scénario**, pas la difficulté des commandes. Chaque lab l'affiche en badge :

| Niveau | Ce que tu y trouves |
|---|---|
| ![Junior](https://img.shields.io/badge/NIVEAU-Junior-16A34A?style=flat-square) | Une notion, une maquette petite |
| ![Intermédiaire](https://img.shields.io/badge/NIVEAU-Interm%C3%A9diaire-F59E0B?style=flat-square) | Plusieurs équipements autour de la notion, avec les bases déjà vues |
| ![Avancé](https://img.shields.io/badge/NIVEAU-Avanc%C3%A9-DC2626?style=flat-square) | Un scénario complet ou un dépannage : une panne à trouver sans l'aide |

## Conventions

| Sujet | Convention |
|---|---|
| Adresses | Plages réservées à la documentation : `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24` et `2001:db8::/32` |
| Équipements | `R1`, `R2` (routeurs), `SW1`, `SW2` (switches), `PC-1`, `PC-2` (PC VPCS) |
| Interfaces | Routeurs : `FastEthernet0/0` (abrégé `fa0/0`), puis `GigabitEthernet1/0`, `GigabitEthernet2/0`, etc. (abrégés `gi1/0`, `gi2/0`, etc.) ; switches : `Ethernet0/x` (abrégé `e0/x`) |
| Mots de passe | Exemples de laboratoire `Lab-...-2026` : ne les réutilise jamais ailleurs |
| Commande refusée | Si ton image ne gère pas une commande, le lab l'indique : passe à la suite |

## Ce que ces labs ne peuvent pas faire

GNS3 simule des routeurs et des switches, pas la radio du Wi-Fi ni les erreurs physiques d'un câble. Ces points sont signalés dans les dossiers concernés.

## Recommencer un lab

Arrête les nœuds sans sauvegarder, ou sur chaque équipement : `erase startup-config` puis `reload`.

## Signaler une erreur

Les labs ont été relus avec soin mais tous n'ont pas encore été exécutés (voir [Progression.md](Progression.md)). Si une commande échoue ou qu'un résultat diffère de celui annoncé, ouvre une *issue* en indiquant : le lab, la version de ton image (`show version`), la commande et ce que tu obtiens.
