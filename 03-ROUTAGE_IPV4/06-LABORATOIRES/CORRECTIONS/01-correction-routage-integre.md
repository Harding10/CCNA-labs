**Niveau de difficulté : Intermédiaire**

# Correction guidée : dépanner des routes statiques IPv4

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Diagnostiquer une panne de bout en bout; séparer défaut de couche 1/2, adressage, route aller et route retour; justifier chaque correction.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

Topologie de dépannage isolée PC-A—R1—R2—PC-B. R1 LAN `192.168.10.1/24`, lien `10.0.12.1/30`; R2 lien `10.0.12.2/30`, LAN `192.168.20.1/24`; PC-A `192.168.10.10/24`, PC-B `192.168.20.10/24`.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. **État initial fautif.** Dans un projet vierge, configurez le scénario exactement comme demandé :
```ios
R1(config)# interface g0/0
R1(config-if)# ip address 192.168.10.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# interface g0/1
R1(config-if)# ip address 10.0.12.1 255.255.255.0
R1(config-if)# no shutdown
R2(config)# interface g0/0
R2(config-if)# ip address 10.0.12.2 255.255.255.252
R2(config-if)# no shutdown
R2(config)# interface g0/1
R2(config-if)# ip address 192.168.20.1 255.255.255.0
R2(config-if)# no shutdown
R1(config)# ip route 192.168.20.0 255.255.255.0 10.0.12.3
```
Configurez PC-A `192.168.10.10/24`, passerelle `192.168.10.1`; configurez
PC-B `192.168.20.10/24`, passerelle erronée `192.168.20.254`. R2 n’a pas
encore de route retour. Notez les symptômes sans corriger.
2. **Correction de couche 3.** Vérifiez d’abord `show ip interface brief` et l’adressage. Remplacez le masque de l’interface R1–R2:
```ios
R1(config)# interface g0/1
R1(config-if)# ip address 10.0.12.1 255.255.255.252
```
L’interface R2–R1 est déjà configurée en /30. Vérifiez le lien avec un ping de R1 vers `10.0.12.2`.
3. **Correction du routage.** Remplacez les routes par:
```ios
R1(config)# no ip route 192.168.20.0 255.255.255.0 10.0.12.3
R1(config)# ip route 192.168.20.0 255.255.255.0 10.0.12.2
R2(config)# ip route 192.168.10.0 255.255.255.0 10.0.12.1
```
Remettez la passerelle de PC-B à `192.168.20.1`.
4. **Validation.** Procédez du proche au distant : ping local de chaque PC
vers sa passerelle; ping entre interfaces de transit; `show ip route`; puis
ping PC-A↔PC-B dans les deux sens. Sauvegardez uniquement l’état final corrigé.

## Vérification et résultats attendus

Après correction, les interfaces sont up/up, le lien /30 est directement connecté, les routes distantes apparaissent S et le ping bidirectionnel réussit. Si un test échoue, vérifiez le premier saut en échec avant de poursuivre.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Un rapport avant/après avec tableau symptôme→commande de preuve→cause→correction, sorties finales et configurations corrigées.

## Atelier pratique GNS3 — Reproduire le même dépannage

Créez `PC-A — R1 — R2 — PC-B`, en reprenant exactement le plan d’adressage de
l’énoncé. Configurez les VPCS avec `ip 192.168.10.10/24 192.168.10.1` et
`ip 192.168.20.10/24 192.168.20.1`. Commencez avec R1 transit en `/24`,
route R1 vers `192.168.20.0/24` via `10.0.12.3`, passerelle PC-B
`192.168.20.254` et aucune route de retour sur R2.

Corrigez ensuite le masque de R1 en `/30`, le next-hop R1 en `10.0.12.2`,
ajoutez sur R2 la route retour vers `192.168.10.0/24` via `10.0.12.1` et
replacez la passerelle de PC-B à `192.168.20.1`. Les préfixes distants doivent
apparaître en `S` et les pings PC-A↔PC-B réussir dans les deux sens.
Restaurez le projet sans sauvegarder les défauts temporaires.
