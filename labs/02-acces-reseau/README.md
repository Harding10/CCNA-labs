# 2. Accès réseau — parcours de TP

Parcours pratique du CCNA 200-301 consacré à l’accès réseau. Chaque document
contient la topologie, l’adressage, les commandes/configurations, les tests et
une panne à injecter puis corriger. Aucune fiche de cours ni rédaction libre
n’est demandée.

## Ordre conseillé

| Étape | TP | Durée | Travail pratique |
|---:|---|---:|---|
| 1 | [VLAN et trunks 802.1Q](./01-vlan-trunks.md) | 45 min | Segmenter deux groupes et vérifier les trunks |
| 2 | [Routage inter-VLAN](./02-routage-inter-vlan.md) | 60 min | Router-on-a-Stick et tests de passerelle |
| 3 | [STP/RSTP](./03-stp-rstp.md) | 75 min | Triangle redondant, élection et bascule |
| 4 | [EtherChannel LACP](./04-etherchannel.md) | 60 min | Agréger deux liens et couper un membre |
| 5 | [CDP et LLDP](./05-decouverte-voisins.md) | 40 min | Découvrir, masquer puis retrouver les voisins |
| 6 | [WLAN](./06-wlan.md) | 60 min | Association WPA2, DHCP et erreur de clé |
| 7 | [Console et SSH](./07-gestion-equipements.md) | 60 min | Gestion in-band et reprise locale par console |

**Environnement :** Packet Tracer est adapté aux TP filaires et doit être
utilisé pour le test WLAN simulé. GNS3 convient avec des images IOS L2/L3
compatibles; certains modèles/IOS n’exposent pas toutes les commandes. Les TP
indiquent les variantes à appliquer ou la solution de repli. Utilisez des
ports isolés de tout réseau de production; adaptez les noms d’interfaces au
matériel.

**Terminez chaque TP** en cochant sa liste de validation et en gardant les
sorties de commandes/pings indiquées. Aucune comparaison théorique ni compte
rendu libre n’est requis.
