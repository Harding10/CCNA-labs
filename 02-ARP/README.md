# ARP — 3 labs

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-INDEX-7C3AED?style=for-the-badge" alt="Type index">
  <img src="https://img.shields.io/badge/DOMAINE-ARP-7C3AED?style=for-the-badge" alt="Domaine arp">
</div>

ARP associe une adresse IP à une adresse MAC. Ces labs te montrent la table ARP des PC, des routeurs, et ce qui se passe quand elle est fausse.

## Ordre conseillé

| Lab | Niveau | Ce que tu fais |
|---|---|---|
| [01 — Observer ARP](lab-01-junior-observer-arp.md) | Junior | Tables ARP, entrée `Incomplete`, table MAC du switch |
| [02 — ARP et passerelle](lab-02-intermediaire-arp-passerelle.md) | Intermédiaire | Pourquoi un PC ne connaît que la MAC de sa passerelle |
| [03 — Dépanner ARP](lab-03-avance-depannage-arp.md) | Avancé | Mauvais VLAN, adresse en double, entrée ARP statique fausse |

## Plateforme

GNS3 : IOSv, IOSvL2, VPCS. Commandes VPCS : `arp`, `clear arp`, `show ip`.

## Recommencer un lab

Arrête les nœuds sans sauvegarder, ou sur chaque équipement : `erase startup-config` puis `reload`.
