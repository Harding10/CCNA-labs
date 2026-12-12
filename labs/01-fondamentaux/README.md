# 1. Fondamentaux — parcours de labs pratiques

Cette séquence ouvre la formation CCNA 200-301 par des manipulations progressives. Chaque fiche demande de monter ou observer une maquette, d'exécuter des commandes/tests, de provoquer ou diagnostiquer une panne et de vérifier une correction. Il n'y a pas de fiche de théorie ni de questionnaire d'exposé. Les adresses de documentation utilisées dans les exemples ne sont pas destinées à être routées sur Internet.

## Ordre et temps de travail

| Ordre | Lab | Niveau principal | Durée principale | Extension pratique |
|---:|---|---|---:|---:|
| 1 | [Monter et dépanner une petite topologie](./01-composants-topologies.md) | Débutant | 45 min | 20 min |
| 2 | [Observer l'encapsulation et le prochain saut](./02-modeles-encapsulation.md) | Débutant | 55 min | 25 min |
| 3 | [Tester l'état d'une interface](./03-medias-interfaces.md) | Débutant | 45 min | 20 min |
| 4 | [Planifier et router IPv4 VLSM](./04-ipv4-sous-reseaux.md) | Débutant + | 75 min | 25 min |
| 5 | [Configurer IPv6 et la découverte de voisins](./05-adressage-ipv6.md) | Débutant + | 60 min | 25 min |
| 6 | [Raccorder un client Wi-Fi](./06-wifi-virtualisation-cloud.md) | Débutant + | 75 min | 25 min |
| 7 | [Diagnostiquer TCP/UDP et les outils IP](./07-tcp-udp-outils-ip.md) | Intermédiaire | 65 min | 25 min |
| | **Total** | **Débutant → intermédiaire** | **7 h** | **2 h 45** |

**Durée complète avec les extensions : 9 h 45.** La durée principale suit une progression du raccordement et de la panne physique vers l'adressage, le routage, les captures et le dépannage de services. Les extensions sont optionnelles et introduisent STP, routes IPv6 multi-routeurs, segmentation WLAN ou diagnostic de passerelle.

## Environnement et règles d'usage

- **Parcours recommandé :** Cisco Packet Tracer. GNS3 convient avec les images que vous êtes autorisé à utiliser; les commandes et fonctions varient selon les équipements.
- **Sans simulateur Cisco :** les fiches proposent des essais locaux sous Linux (`iproute2`, Python, `tcpdump`, `curl`) ou des commandes d'observation Windows/macOS. Certaines variantes locales vérifient un lien ou un hôte, pas une topologie complète : les limites sont signalées dans la fiche.
- Exécutez uniquement les pannes sur la maquette ou un réseau qui vous appartient / pour lequel vous avez une autorisation. Ne rendez aucun secret ni détail personnel.
- Pour chaque lab, conservez schéma, configurations utiles, commandes réellement exécutées, observations avant/pendant/après panne et preuve de restauration. Ne présentez jamais une fonction absente du simulateur comme observée.
