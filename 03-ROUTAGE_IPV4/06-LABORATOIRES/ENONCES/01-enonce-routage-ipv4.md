**Niveau de difficulté : Intermédiaire**

# Énoncé pratique : dépanner des routes statiques IPv4

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Diagnostiquer puis corriger une panne de routage statique entre deux LAN IPv4.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

Utilisez deux routeurs et deux hôtes : `PC-A — R1 — R2 — PC-B`. R1 LAN :
`192.168.10.1/24`, transit `10.0.12.1/30`; R2 transit `10.0.12.2/30`,
LAN `192.168.20.1/24`. PC-A : `192.168.10.10/24`, passerelle
`192.168.10.1`; PC-B : `192.168.20.10/24`, passerelle `192.168.20.1`.
Réalisez le lab dans Packet Tracer ou GNS3 isolé.

## Configuration et observations

1. Configurez les adresses des quatre interfaces et les deux hôtes selon le plan.
2. Vérifiez `show ip interface brief`, puis confirmez depuis chaque routeur que le voisin de transit répond.
3. Avant d’ajouter les routes, testez les pings locaux vers chaque passerelle et notez l’échec du ping entre les LAN.
4. Relevez les trois défauts préparés dans le scénario : masque incorrect sur R1 côté transit, next-hop erroné dans la route de R1 et passerelle par défaut incorrecte sur PC-B. R2 n’a pas encore de route de retour.
5. Corrigez un défaut à la fois, dans l’ordre masque → next-hop/route aller → passerelle et route retour. Après chaque correction, consignez le résultat des tests sans modifier d’autres paramètres.
6. Vérifiez les routes statiques dans `show ip route`, testez le ping PC-A↔PC-B dans les deux sens, puis restaurez le projet ou sauvegardez uniquement son état corrigé.

## Vérification et résultats attendus

Les interfaces sont `up/up`, les deux routes statiques distantes sont présentes et le ping entre PC-A et PC-B réussit dans les deux sens. Le rapport identifie séparément les causes et prouve la correction de chacune.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Rendre le fichier Packet Tracer/GNS3, le schéma et le plan IP, les configurations avant/après, les sorties de vérification et un tableau symptôme → preuve → cause → correction.

## Atelier pratique GNS3 — Reproduire le même dépannage

**Scénario :** Rétablir la connectivité IPv4 entre les deux LAN après avoir trouvé les mêmes défauts que dans l’énoncé.

### Topologie et mise en place

1. Créez `PC-A — R1 — R2 — PC-B`; reprenez exactement le plan d’adressage de l’énoncé. Configurez les VPCS avec `ip 192.168.10.10/24 192.168.10.1` et `ip 192.168.20.10/24 192.168.20.1`.
2. Adressez `Gi0/0` LAN et `Gi0/1` transit sur chaque routeur. Commencez par un état fautif : R1 transit en `/24`, route de R1 vers `192.168.20.0/24` via `10.0.12.3`, passerelle PC-B `192.168.20.254`, et aucune route de retour sur R2.

### Configuration IOS / VPCS

Appliquez les corrections une par une : masque `/30` sur R1, route aller via
`10.0.12.2`, route retour sur R2 via `10.0.12.1` et passerelle PC-B
`192.168.20.1`. `show ip route` doit montrer les préfixes distants en `S`;
les pings PC-A↔PC-B doivent réussir dans les deux sens.

### Dépannage et remise à zéro

Vérifiez `show ip interface brief`, le masque du transit, le next-hop, la
passerelle et la route retour. Restaurer l’état initial en supprimant seulement
les routes ajoutées et en rechargeant le projet GNS3 non sauvegardé.
