# CCNA 200-301 & Network Engineering Labs 🚀

Bienvenue dans ce dépôt consacré à mes travaux pratiques d’ingénierie réseau
et de sécurité réalisés sous **GNS3** et **Cisco Packet Tracer**.

---

## Vue d’ensemble & démarche

Ce référentiel rassemble deux types de réalisations techniques :

1. **Laboratoires CCNA reproduits et enrichis** : mise en pratique de scénarios
   de référence, complétée par des schémas, configurations, vérifications et
   explications adaptées aux équipements et aux images IOS utilisés.
2. **Architectures et laboratoires personnels** : topologies réseau et
   sécurité conçues sous GNS3 ou Cisco Packet Tracer, autour de sujets comme
   les architectures d’entreprise, la redondance, les VPN, la segmentation et
   les pare-feu.

Les laboratoires de référence s’inspirent notamment du dépôt
[EZAZ-2281/CCNA-200-301-Lab](https://github.com/EZAZ-2281/CCNA-200-301-Lab)
et des formations de Neil Anderson, Jeremy’s IT Lab et David Bombal.

---

## Index des laboratoires et architectures

### Parcours complet CCNA 200-301

Le parcours d’apprentissage est organisé selon les six domaines du programme
CCNA. Chaque fiche présente un niveau de difficulté, un scénario, des tâches
détaillées et une correction pour vérifier et reproduire le laboratoire.

| Domaine | Fiches |
|---|---|
| Fondamentaux des réseaux | [Parcours et labs](./labs/01-fondamentaux/README.md) |
| Accès réseau | [Parcours et labs](./labs/02-acces-reseau/README.md) |
| Connectivité IP | [Parcours et labs](./labs/03-connectivite-ip/README.md) |
| Services IP | [Parcours et labs](./labs/04-services-ip/README.md) |
| Fondamentaux de la sécurité | [Parcours et labs](./labs/05-securite/README.md) |
| Automatisation et programmabilité | [Parcours et labs](./labs/06-automatisation/README.md) |

Voir le [guide du parcours et la liste complète](./labs/README.md). Les fiches
sont originales et s’inspirent du format pratique du lab
[EtherChannel de référence](https://github.com/EZAZ-2281/CCNA-200-301-Lab/blob/main/02-etherchannel/anderson.md),
sans en reprendre le contenu.

### 1. Labs CCNA reproduits et améliorés

| Dossier | Thème et contenu | Simulateur et équipements | Source | Statut |
|---|---|---|---|---|
| [`05-vtp-dtp`](./05-vtp-dtp/jeremie-harding.md) | **VLAN, VTP, trunks 802.1Q et routage inter-VLAN** — VLAN ENG et SALE, rôles VTP serveur/transparent/client, ports d’accès, trunks, plan d’adressage et tests de connectivité | **GNS3** (`SW1`, `SW2`, `SW3`, `R1`) | Inspiré de `EZAZ-2281` et de labs CCNA | ✅ Corrigé disponible |

### 2. Labs et architectures personnels

| Dossier | Architecture et objectifs techniques | Technologies et simulateurs | Statut |
|---|---|---|---|
| *(À venir)* | **Architecture hiérarchique d’entreprise** (Core / Distribution / Access avec redondance Dual-Homing) | GNS3 / Packet Tracer, Cisco IOS, STP, EtherChannel, routage | 🔄 En cours |
| *(À venir)* | **Accès distant sécurisé** (VPN, authentification multi-facteurs et pare-feu) | GNS3, OpenVPN, MFA, Linux / pfSense | 🔄 En cours |

---

## Contenu des laboratoires

Selon le laboratoire, son dossier peut contenir :

- un document de présentation ou un corrigé avec le contexte, le plan
  d’adressage, les étapes de configuration et les commandes de vérification ;
- une image de la topologie ;
- des fichiers de configuration ou de simulation (`.pkt`, projets GNS3),
  lorsqu’ils sont disponibles.

Par exemple, le corrigé du lab VTP/DTP se trouve dans
[`05-vtp-dtp/jeremie-harding.md`](./05-vtp-dtp/jeremie-harding.md), et son
image dans [`image/05-lab.png`](./image/05-lab.png).

---

## Démarrer

Cloner le dépôt :

```bash
git clone https://github.com/Harding10/CCNA-labs.git
cd CCNA-labs
```

Ouvrir ensuite le dossier du laboratoire souhaité et suivre sa fiche de
travail, puis comparer le résultat avec la correction détaillée.

---

## À propos de l’auteur

**DEGRY Jérémie Harding Beh** — *Network, Systems & Security Engineer*  
🔗 [LinkedIn](https://www.linkedin.com/in/jeremie-harding) • 🐙 GitHub :
[@Harding10](https://github.com/Harding10)
