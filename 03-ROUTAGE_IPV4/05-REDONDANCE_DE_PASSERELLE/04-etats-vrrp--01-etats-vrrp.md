**Niveau de difficulté : Avancé**

# Étudier les états VRRP et la bascule

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Reconnaître les rôles Master/Backup; observer Advertisement et délai de bascule; tester priorité et panne sans couper un réseau partagé.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

Deux routeurs R1/R2 sur le LAN isolé `192.168.10.0/24` (R1 .2, R2 .3); VIP `.1`; PC-A `.10` utilise `.1`. R1 priorité 120, R2 priorité par défaut. Utilisez VRRPv2 IPv4.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez le groupe VRRP 10 sur les deux interfaces LAN avec la VIP `192.168.10.1`; sur R1 ajoutez `vrrp 10 priority 120` et `vrrp 10 preempt`. Vérifiez `show vrrp` et gardez les deux routeurs opérationnels.
2. Notez le rôle Master/Backup et l’intervalle d’annonce. Sur la plateforme qui expose les détails, consignez l’état VRRP; VRRP utilise principalement les états Initialize, Master et Backup.
3. Simulez une panne contrôlée en arrêtant l’interface LAN de R1 dans l’émulateur. Mesurez le temps jusqu’à Master sur R2 et testez le ping PC-A vers VIP. Remettez l’interface en service et observez le retour de R1 avec préemption.
4. Optionnel si supporté: créez en configuration globale un objet de suivi, par exemple `track 1 interface g0/1 line-protocol`, puis sur l’interface LAN configurez `vrrp 10 track 1 decrement 30`. Vérifiez que la priorité effective baisse; la syntaxe et la prise en charge varient selon IOS.

## Vérification et résultats attendus

Après perte des annonces du Master, Backup prend le rôle Master dans le délai VRRP. La préemption permet au R1 prioritaire revenu de reprendre. Les timers exacts dépendent de l’intervalle, de la version et de la plateforme.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Chronologie état/heure/ping avant panne, pendant bascule et après retour; configuration utilisée et limites de support.

## Atelier pratique GNS3 — Étudier les états VRRP et la bascule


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
