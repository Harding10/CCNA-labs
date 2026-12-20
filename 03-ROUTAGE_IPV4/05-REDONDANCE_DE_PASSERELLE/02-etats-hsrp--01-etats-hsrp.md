**Niveau de difficulté : Avancé**

# Observer les états HSRP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Suivre les états HSRP et les Hello; distinguer Standby et Active; tester la reprise et le préempt dans un segment isolé.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

Deux routeurs R1/R2 et PC-A sur le même LAN de laboratoire `192.168.10.0/24`; R1 .2, R2 .3, IP virtuelle HSRP .1, PC-A .10 passerelle .1. Liens WAN simulés par Loopback0 sur chaque routeur; pas de réseau extérieur réel.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Reliez R1, R2 et PC-A au même switch virtuel. Configurez les IP LAN (R1 .2, R2 .3) et les loopbacks de test; définissez PC-A avec passerelle .1.
2. Configurez un groupe HSRP commun (syntaxe HSRPv1 classique):
```ios
R1(config)# interface g0/0
R1(config-if)# standby 10 ip 192.168.10.1
R1(config-if)# standby 10 priority 120
R1(config-if)# standby 10 preempt
R2(config)# interface g0/0
R2(config-if)# standby 10 ip 192.168.10.1
```
3. Sur les deux routeurs, observez `show standby brief` puis `show standby g0/0`. Attendez les états init/listen/speak/standby/active; délais et commandes disponibles varient avec IOS.
4. Depuis PC-A, pingez la passerelle virtuelle. Arrêtez l’interface LAN du routeur Active dans le lab et observez la transition du Standby vers Active; restaurez avec `no shutdown`. Comparez le rôle au ping.

## Vérification et résultats attendus

Les deux routeurs partagent le même groupe et la même VIP; un seul est Active, l’autre Standby. `preempt` permet au routeur de priorité supérieure de reprendre Active après retour. Ne branchez pas une VIP du lab sur un LAN réel.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Sorties `show standby` à chaque état, résultats ping avant/pendant/après panne et diagramme des rôles.

## Atelier pratique GNS3 — Observer les états HSRP


**Scénario :** Deux routeurs fournissent une passerelle virtuelle HSRP à PC-A; la bascule est testée en arrêtant une interface de lab.

### Topologie et mise en place

1. Reliez `R1`, `R2` et `PC-A (VPCS)` au même switch/LAN `192.0.2.0/24`; R1=`.2`, R2=`.3`, IP virtuelle=`.1`; définissez R1 préféré.
2. Sur les deux routeurs, configurez l’adresse physique de `Gi0/0`, activez-la et appliquez :

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.2 255.255.255.0
R1(config-if)# standby 10 ip 192.0.2.1
R1(config-if)# standby 10 priority 120
R1(config-if)# standby 10 preempt
R1(config-if)# no shutdown
R2(config)# interface gi0/0
R2(config-if)# ip address 192.0.2.3 255.255.255.0
R2(config-if)# standby 10 ip 192.0.2.1
R2(config-if)# standby 10 preempt
R2(config-if)# no shutdown
```

`show standby brief` doit indiquer R1 Active et R2 Standby; VPCS `ip 192.0.2.10/24 192.0.2.1`, `ping 192.0.2.1`. Le ping doit continuer ou reprendre vers l’IP virtuelle après bascule.

### Dépannage et remise à zéro

Dépannage : vérifiez VLAN, groupe, IP virtuelle et état de chaque interface. Testez `shutdown` sur R1 puis rétablissez avec `no shutdown`; supprimez `standby 10 ...` ou restaurez le projet.
