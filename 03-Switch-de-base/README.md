# Switch de base — 3 labs

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-INDEX-7C3AED?style=for-the-badge" alt="Type index">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

Configurer un switch Cisco, comprendre sa table MAC et lire l'état de ses interfaces.

## Ordre conseillé

| Lab | Niveau | Ce que tu fais |
|---|---|---|
| [01 — Configuration de base](lab-01-junior-configuration-switch.md) | Junior | Nom, mot de passe, bannière, adresse de gestion, descriptions |
| [02 — La table MAC](lab-02-junior-table-mac.md) | Junior | Apprentissage, vieillissement, entrée statique |
| [03 — États des interfaces](lab-03-intermediaire-etat-interfaces.md) | Intermédiaire | Lire et diagnostiquer `up`, `down`, `administratively down`, `inactive` |

## Plateforme

GNS3 : IOSvL2 pour les switches, VPCS pour les PC. Interfaces `GigabitEthernet0/x`.

## Limite de GNS3

Les interfaces sont virtuelles : tu ne peux pas y reproduire une désadaptation de duplex, des collisions ou des erreurs CRC. Ces compteurs existent sur du matériel réel ; le lab 03 explique comment les lire.

## Recommencer un lab

Arrête les nœuds sans sauvegarder, ou sur chaque équipement : `erase startup-config` puis `reload`.
