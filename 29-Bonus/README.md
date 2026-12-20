# Bonus — 2 labs

Deux sujets que tu rencontreras en entreprise, mais qui ne figurent plus dans la liste officielle des objectifs de l'examen CCNA v2.0. À faire après le reste.

## Ordre conseillé

| Lab | Niveau | Ce que tu fais |
|---|---|---|
| [01 — VTP](lab-01-intermediaire-vtp.md) | Intermédiaire | Propager les VLAN d'un switch à l'autre, et le danger de cette propagation |
| [02 — QoS : classer et marquer](lab-02-intermediaire-qos-marquage.md) | Intermédiaire | Reconnaître un trafic, le marquer, mesurer avec les compteurs |

## Plateforme

GNS3 : IOSv, IOSvL2. Dans le lab QoS, le comportement dépend de l'image : si une commande est refusée, note-le.

## Recommencer un lab

Arrête les nœuds sans sauvegarder, ou sur chaque équipement : `erase startup-config` puis `reload`.
