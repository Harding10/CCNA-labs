# Switch de base — 3 labs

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
