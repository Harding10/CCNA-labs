**Niveau de difficulté : Avancé**

# Configurer une passerelle virtuelle VRRP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Créer une IP virtuelle VRRP; choisir Master par priorité; vérifier l’accès hôte via la passerelle commune et comparer avec HSRP.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1/R2 partagent le LAN virtuel `192.168.10.0/24`: R1 .2, R2 .3, VIP VRRP .1; PC-A .10, passerelle .1. Ajouter des loopbacks ou un serveur de test local si nécessaire. VRRPv2 IPv4 en maquette isolée.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Vérifiez que la plateforme prend en charge VRRP et que les deux routeurs sont dans le même domaine L2. Configurez leurs adresses LAN et PC-A.
2. Sur les deux routeurs, configurez le même numéro de groupe et la même VIP; augmentez la priorité sur R1 et activez la préemption selon support IOS:
```ios
R1(config)# interface g0/0
R1(config-if)# vrrp 10 ip 192.168.10.1
R1(config-if)# vrrp 10 priority 120
R1(config-if)# vrrp 10 preempt
R2(config)# interface g0/0
R2(config-if)# vrrp 10 ip 192.168.10.1
```
3. Vérifiez `show vrrp brief` (ou `show vrrp`) et pingez `192.168.10.1` depuis PC-A. Observez l’adresse MAC virtuelle VRRP et comparez-la à HSRP si un autre lab a été fait.
4. Arrêtez l’interface LAN de R1 uniquement dans l’émulateur et observez R2 devenir Master; réactivez R1. Si VRRP est absent dans Packet Tracer, utilisez une image IOS/émulateur qui l’implémente, sans remplacer silencieusement les commandes par HSRP.

## Vérification et résultats attendus

Un seul routeur est Master, l’autre Backup; R1 doit normalement gagner avec priorité supérieure et préemption activée. La syntaxe et les commandes show varient selon version IOS/IOSv.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Extraits d’état VRRP, test ping, MAC virtuelle observée et comparaison concise des rôles Master/Backup avec HSRP Active/Standby.

## Atelier pratique GNS3 — Configurer une passerelle virtuelle VRRP


**Scénario :** Deux routeurs fournissent une passerelle virtuelle VRRP à PC-A; la bascule est testée en arrêtant une interface de lab.

### Topologie et mise en place

1. Reliez `R1`, `R2` et `PC-A (VPCS)` au même switch/LAN `192.0.2.0/24`; R1=`.2`, R2=`.3`, IP virtuelle=`.1`; définissez R1 préféré.
2. Sur les deux routeurs, configurez l’adresse physique de `Gi0/0`, activez-la et appliquez :

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.2 255.255.255.0
R1(config-if)# vrrp 10 ip 192.0.2.1
R1(config-if)# vrrp 10 priority 120
R1(config-if)# no shutdown
R2(config)# interface gi0/0
R2(config-if)# ip address 192.0.2.3 255.255.255.0
R2(config-if)# vrrp 10 ip 192.0.2.1
R2(config-if)# no shutdown
```

`show vrrp brief` doit indiquer R1 Master et R2 Backup; VPCS `ip 192.0.2.10/24 192.0.2.1`, `ping 192.0.2.1`. La commande/implémentation VRRP varie selon l’image IOSv.

### Dépannage et remise à zéro

Dépannage : vérifiez même segment, groupe, IP virtuelle, priorité et état interface. `shutdown` seulement sur R1 pour tester, puis `no shutdown`; supprimez la config VRRP du groupe après relevés.
