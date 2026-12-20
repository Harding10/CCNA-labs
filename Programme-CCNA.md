# Programme CCNA 200-301 v2.0 — où s'entraîner dans ce dépôt

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

Cette carte relie les objectifs de l'examen **CCNA 200-301 v2.0** aux dossiers de labs. Elle indique aussi, honnêtement, ce que les labs **ne couvrent pas** : un dépôt de maquettes ne remplace pas la révision de tout le programme.

La v2.0 commence le **3 février 2027** (la v1.1 se termine la veille), d'après les annonces de Cisco. Vérifie les dates et le détail des objectifs sur le site officiel de Cisco avant de t'inscrire.

Légende de la couverture : **Pratique** = des labs complets ; **Partielle** = une partie seulement ; **Non pratiquée** = notion à réviser autrement (cours, documentation, matériel réel).

| Domaine | Pondération |
|---|---:|
| 1. Infrastructure et connectivité réseau | 25 % |
| 2. Commutation et accès réseau | 25 % |
| 3. Routage IP | 20 % |
| 4. Services réseau et sécurité | 20 % |
| 5. IA, opérations et gestion réseau | 10 % |

## 1. Infrastructure et connectivité réseau

| Objectif | Dossier | Couverture |
|---|---|---|
| 1.1 Diagnostic des interfaces et câbles cuivre/fibre | [03-Switch-de-base](03-Switch-de-base/) lab 03 | Partielle : lecture de l'état des interfaces. Duplex, CRC et fibre demandent du matériel réel. |
| 1.2 Hyperviseurs, machines virtuelles, conteneurs | — | Non pratiquée |
| 1.3 Adressage et subnetting IPv4 | [04-IPv4-Subnetting](04-IPv4-Subnetting/) | Pratique |
| 1.4 Adressage IPv6, EUI-64 | [25-IPv6](25-IPv6/) | Pratique |
| 1.5 Principes Wi-Fi (bandes, canaux, RF, sécurité) | [24-WiFi](24-WiFi/) | Partielle : sécurité et SSID ; la radio n'est pas simulée |
| 1.6 Dépannage de clients (Windows, macOS, Linux) | [01-Ping-ICMP](01-Ping-ICMP/), [05-DHCP](05-DHCP/) lab 06 | Partielle : vue côté équipements et VPCS |
| 1.7 DHCPv4 : client, serveur, relais | [05-DHCP](05-DHCP/) | Pratique |

## 2. Commutation et accès réseau

| Objectif | Dossier | Couverture |
|---|---|---|
| 2.1 Interfaces L2/L3, trunks 802.1Q, EtherChannel/LACP, SVI | [07-VLAN](07-VLAN/), [08-Trunk](08-Trunk/), [09-Inter-VLAN](09-Inter-VLAN/), [10-EtherChannel](10-EtherChannel/) | Pratique |
| 2.2 Ports d'accès : PC, imprimantes, téléphones, AP, hôtes virtuels | [07-VLAN](07-VLAN/) lab 02, [24-WiFi](24-WiFi/) lab 02 | Partielle |
| 2.3 CDP et LLDP | [12-CDP-LLDP](12-CDP-LLDP/) | Pratique |
| 2.4 Dépannage L2/L3 : `show`, journaux, ping, traceroute, captures | [01-Ping-ICMP](01-Ping-ICMP/), [23-Syslog-NTP](23-Syslog-NTP/) | Pratique |
| 2.5 Rapid PVST+, PortFast, Root Guard, Loop Guard, BPDU Guard | [11-STP](11-STP/) | Pratique (Loop Guard : configuration seulement) |

## 3. Routage IP

| Objectif | Dossier | Couverture |
|---|---|---|
| 3.1 Lire la table de routage | [13-Routage-statique](13-Routage-statique/) lab 01 | Pratique |
| 3.2 Routes statiques IPv4 et IPv6, flottantes | [13-Routage-statique](13-Routage-statique/), [25-IPv6](25-IPv6/) lab 03 | Pratique |
| 3.3 OSPFv2 et OSPFv3, zone unique, DR/BDR, router-id | [14-OSPF](14-OSPF/), [25-IPv6](25-IPv6/) lab 04 | Pratique |
| 3.4 HSRP et VRRP | [15-HSRP-VRRP](15-HSRP-VRRP/) | Pratique |

## 4. Services réseau et sécurité

| Objectif | Dossier | Couverture |
|---|---|---|
| 4.1 Comptes locaux, AAA TACACS+/RADIUS | [19-SSH-AAA](19-SSH-AAA/) | Partielle : RADIUS configuré, sans serveur réel ; TACACS+ décrit |
| 4.2 Gestion des fichiers par SFTP/SCP | [20-SFTP-SCP](20-SFTP-SCP/) | Partielle : SCP pratiqué ; SFTP expliqué |
| 4.3 NAT et PAT | [16-NAT-PAT](16-NAT-PAT/) | Pratique |
| 4.4 DNS : enregistrements A, AAAA, CNAME, MX, NS, PTR | [06-DNS](06-DNS/) | Partielle : un routeur ne gère que les enregistrements A. Les autres demandent un vrai serveur (BIND). |
| 4.5 VPN IPsec : accès distant et site à site | [21-VPN-IPsec](21-VPN-IPsec/) | Partielle : site à site pratiqué, accès distant non |
| 4.6 ACL standard, étendues, numérotées, nommées | [17-ACL](17-ACL/) | Pratique |
| 4.7 DHCP Snooping, DAI, Storm Control, RA Guard, Port Security | [18-Securite-switch](18-Securite-switch/) | Partielle : RA Guard non pratiqué ; Storm Control en configuration |

## 5. IA, opérations et gestion réseau

| Objectif | Dossier | Couverture |
|---|---|---|
| 5.1 IA agentique dans les opérations | [27-IA-reseau](27-IA-reseau/) | Partielle : évaluation critique d'une réponse d'IA |
| 5.2 Choix d'un prompt : classification des données, format, persona | [27-IA-reseau](27-IA-reseau/) | Partielle |
| 5.3 Gestion device-based, cloud, controller, automation, IaC | [26-Ansible](26-Ansible/) | Partielle : automatisation pratiquée ; les autres modes de gestion sont à réviser |
| 5.4 SNMP | [22-SNMP](22-SNMP/) | Pratique |
| 5.5 Ansible pour exécuter des commandes | [26-Ansible](26-Ansible/) | Pratique |
| 5.6 Syslog : messages, niveaux, facilities | [23-Syslog-NTP](23-Syslog-NTP/) | Pratique |

## Hors objectifs v2.0

NTP (inclus dans [23-Syslog-NTP](23-Syslog-NTP/)), VTP et QoS ([29-Bonus](29-Bonus/)) ne figurent plus dans la liste de l'examen, mais restent utiles en entreprise.

## À propos des maquettes

Les labs utilisent GNS3 avec des images IOSv et IOSvL2 : leur comportement peut différer d'un vrai équipement. Un lab signale quand une commande dépend de l'image.
