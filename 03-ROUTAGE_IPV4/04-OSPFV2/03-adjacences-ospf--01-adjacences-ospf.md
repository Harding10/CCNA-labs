**Niveau de difficulté : Avancé**

# Former et dépanner une adjacence OSPF

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Vérifier paramètres d’adjacence; reconnaître une incompatibilité de temporisateurs; corriger et confirmer l’état FULL.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

Deux routeurs R1/R2 directement reliés sur Ethernet `10.0.12.0/30`, même aire 0. Router IDs `1.1.1.1`/`2.2.2.2`; les interfaces sont dans le même sous-réseau et le lien reste opérationnel.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez OSPF sur le lien des deux routeurs, avec `router-id` unique. Utilisez `network 10.0.12.0 0.0.0.3 area 0`, puis vérifiez `show ip ospf neighbor` (FULL attendu sur lien p2p; selon type Ethernet, l’état adjacent suit l’élection).
2. Sur R1 seulement, créez intentionnellement un mismatch: `interface g0/0`, `ip ospf hello-interval 5`. Sur R2, laissez les valeurs par défaut. Consultez `show ip ospf interface g0/0` sur les deux routeurs et le journal `show logging`.
3. Corrigez avec `no ip ospf hello-interval` sur R1 (ou configurez les mêmes Hello/Dead sur les deux extrémités). Vérifiez la transition vers FULL.
4. Vérifiez aussi l’aire, le masque réseau, l’authentification si utilisée et l’état des interfaces; ne modifiez qu’un paramètre à la fois. Ne laissez pas volontairement le mismatch après le lab.

## Vérification et résultats attendus

Un mismatch Hello/Dead empêche l’établissement; les temporisateurs doivent correspondre sur le segment. Après correction, R1 et R2 deviennent voisins. Les timers par défaut diffèrent selon type réseau/plateforme, donc comparer les sorties locales.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Une fiche de dépannage avec symptôme, commande de diagnostic, paramètre fautif, correction et états voisin avant/après.

## Atelier pratique GNS3 — Former et dépanner une adjacence OSPF


**Scénario :** Deux routeurs IOSv échangent un préfixe distant avec OSPFv2 aire 0; vérifiez voisinage et route apprise.

### Topologie et mise en place

1. Reliez R1 `Gi0/1` à R2 `Gi0/0` sur `10.0.12.0/30`; ajoutez un LAN `192.0.2.0/24` derrière R1 et `198.51.100.0/24` derrière R2.
2. Configurez interfaces, Router IDs uniques et OSPF aire 0 sur les trois préfixes.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# interface gi0/1
R1(config-if)# ip address 10.0.12.1 255.255.255.252
R1(config-if)# no shutdown
R1(config)# router ospf 1
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 192.0.2.0 0.0.0.255 area 0
R1(config-router)# network 10.0.12.0 0.0.0.3 area 0
R2(config)# interface gi0/0
R2(config-if)# ip address 10.0.12.2 255.255.255.252
R2(config-if)# no shutdown
R2(config)# interface gi0/1
R2(config-if)# ip address 198.51.100.1 255.255.255.0
R2(config-if)# no shutdown
R2(config)# router ospf 1
R2(config-router)# router-id 2.2.2.2
R2(config-router)# network 10.0.12.0 0.0.0.3 area 0
R2(config-router)# network 198.51.100.0 0.0.0.255 area 0
```

`show ip ospf neighbor` doit afficher FULL; `show ip route ospf` affiche le réseau LAN distant en `O`. VPCS avec passerelles .1 doivent réussir le ping inter-LAN.

### Dépannage et remise à zéro

Contrôlez les adresses, wildcard, aire et Router IDs avec `show ip interface brief`, `show ip protocols` et `show ip ospf neighbor`; retirez OSPF et restaurez la configuration après le test.
