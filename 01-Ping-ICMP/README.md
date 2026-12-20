# Ping et ICMP — 5 labs

<div align="center">
  <img src="https://img.shields.io/badge/PARCOURS-5%20LABS-2563EB?style=for-the-badge" alt="Parcours de 5 labs">
  <img src="https://img.shields.io/badge/TH%C3%88ME-PING%20%26%20ICMP-7C3AED?style=for-the-badge" alt="Thème ping et ICMP">
  <img src="https://img.shields.io/badge/ENVIRONNEMENT-GNS3-059669?style=for-the-badge" alt="Environnement GNS3">
</div>

Tu apprends à tester une connexion réseau, étape par étape : le ping local, la passerelle, un autre réseau, puis le dépannage. Tous les labs contiennent la configuration complète à recopier.

## Ordre conseillé

| Lab | Niveau | Ce que tu fais |
|---|---|---|
| [01 — Premier ping](lab-01-junior-premier-ping.md) | Junior | Configurer 2 PC et un switch, ping local, table MAC |
| [02 — Capturer un ping](lab-02-junior-capturer-ping.md) | Junior | Voir ARP et ICMP dans Wireshark |
| [03 — Passerelle et autre réseau](lab-03-junior-ping-passerelle.md) | Junior | Routeur entre 2 LAN, ping et `trace` |
| [04 — Ping étendu et traceroute](lab-04-intermediaire-ping-etendu-traceroute.md) | Intermédiaire | 3 routeurs, `ping ... source`, `traceroute` |
| [05 — Dépanner de bout en bout](lab-05-avance-depannage-connectivite.md) | Avancé | 4 pannes à trouver sur la maquette du lab 04 |

## Plateforme

GNS3 : routeurs IOSv, switches IOSvL2, PC en VPCS. Interfaces `GigabitEthernet0/x`.

## Commandes VPCS utiles

| Commande | Effet |
|---|---|
| `ip 192.0.2.10/24 192.0.2.1` | Adresse, masque et passerelle |
| `ping 192.0.2.11 -c 4` | 4 pings |
| `trace 203.0.113.10` | Chemin vers une destination |
| `arp` / `clear arp` | Voir / vider la table ARP |
| `show ip` | Résumé de la configuration |
| `save` | Enregistrer la configuration du PC |

## Recommencer un lab

Arrête les nœuds sans sauvegarder, ou sur chaque équipement : `erase startup-config` puis `reload`.
