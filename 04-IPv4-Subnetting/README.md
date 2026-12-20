# IPv4 et sous-réseaux — 4 labs

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-INDEX-7C3AED?style=for-the-badge" alt="Type index">
  <img src="https://img.shields.io/badge/DOMAINE-IPV4-7C3AED?style=for-the-badge" alt="Domaine ipv4">
</div>

Tu apprends à lire un masque, à découper un réseau, à gérer des tailles de réseaux différentes (VLSM) et à reconnaître un plan d'adressage faux.

## Ordre conseillé

| Lab | Niveau | Ce que tu fais |
|---|---|---|
| [01 — Un mauvais masque](lab-01-junior-mauvais-masque.md) | Junior | Deux PC avec des masques différents : qui peut parler à qui ? |
| [02 — Découper un /24 en quatre /26](lab-02-junior-decouper-en-26.md) | Junior | Quatre sous-réseaux sur un routeur, avec leurs plages |
| [03 — VLSM](lab-03-intermediaire-vlsm.md) | Intermédiaire | Trois LAN de tailles différentes et deux liaisons /30 sur 3 routeurs |
| [04 — Corriger un plan d'adressage](lab-04-avance-plan-adressage-defectueux.md) | Avancé | Adresses interdites et chevauchements : repérer et corriger |

## Plateforme

GNS3 : IOSv, IOSvL2, VPCS. Interfaces `GigabitEthernet0/x`.

## Recommencer un lab

Arrête les nœuds sans sauvegarder, ou sur chaque équipement : `erase startup-config` puis `reload`.
