# IPv4 et sous-réseaux — 4 labs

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
