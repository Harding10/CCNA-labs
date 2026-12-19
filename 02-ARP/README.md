# ARP — 3 labs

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
