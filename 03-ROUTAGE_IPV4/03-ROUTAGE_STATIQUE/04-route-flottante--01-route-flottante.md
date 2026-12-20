**Niveau de difficulté : Intermédiaire**

# Mettre en place une route statique flottante

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Créer une route de secours avec AD supérieure; simuler une panne locale; vérifier bascule et retour au chemin primaire.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1 vers un réseau de test `192.168.30.0/24` via deux routeurs adjacents: primaire R2 (`10.0.12.0/30`) et secours R3 (`10.0.13.0/30`). R2 et R3 annoncent la même destination de test sur une interface/loopback dans l’environnement isolé.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez les deux liens et routes retour nécessaires. Vérifiez que les deux next-hop sont joignables.
2. Sur R1, installez la primaire (AD 1 par défaut) et le secours (AD 20):
```ios
R1(config)# ip route 192.168.30.0 255.255.255.0 10.0.12.2
R1(config)# ip route 192.168.30.0 255.255.255.0 10.0.13.2 20
R1# show ip route 192.168.30.0
```
3. Pingez la cible distante. Arrêtez uniquement le lien primaire avec `shutdown` sur l’interface de R1 vers R2. Vérifiez la table et le ping; redémarrez ensuite le lien avec `no shutdown`.
4. Discutez de la détection de panne: si l’interface reste up alors que l’amont est inaccessible, une route statique simple peut rester installée; cette maquette n’implémente pas IP SLA.

## Vérification et résultats attendus

La route primaire S [1/0] est active initialement; après perte de son interface/next-hop connecté, la route S [20/0] prend le relais. Au rétablissement du primaire, l’AD plus basse redevient préférée.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Les tables et pings avant/pendant/après panne, les commandes de routes et une limite de cette méthode de bascule.

## Atelier pratique GNS3 — Mettre en place une route statique flottante


**Scénario :** Une route statique de secours doit prendre le relais après la perte du chemin primaire.

### Topologie et mise en place

1. Construisez le chemin primaire `R1—R2` et le secours `R1—R3—R2`, avec LAN utilisateur sur R1 et LAN serveur sur R2. Utilisez `10.0.12.0/30` (primaire), `10.0.13.0/30` (R1–R3), `10.0.23.0/30` (R3–R2), LANs `192.0.2.0/24` et `198.51.100.0/24`.
2. Attribuez R1 Gi0/0 `.1`/24, Gi0/1 `10.0.12.1`/30, Gi0/2 `10.0.13.1`/30; R2 Gi0/0 `10.0.12.2`/30, Gi0/1 `.1`/24, Gi0/2 `10.0.23.2`/30; R3 Gi0/0 `10.0.13.2`/30, Gi0/1 `10.0.23.1`/30. Configurez `no shutdown` partout.
3. VPCS : `PC-A> ip 192.0.2.10/24 192.0.2.1`; `PC-B> ip 198.51.100.10/24 198.51.100.1`.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# interface gi0/1
R1(config-if)# ip address 10.0.12.1 255.255.255.252
R1(config-if)# no shutdown
R2(config)# interface gi0/0
R2(config-if)# ip address 10.0.12.2 255.255.255.252
R2(config-if)# no shutdown
R2(config)# interface gi0/1
R2(config-if)# ip address 198.51.100.1 255.255.255.0
R2(config-if)# no shutdown
R2(config)# interface gi0/2
R2(config-if)# ip address 10.0.23.2 255.255.255.252
R2(config-if)# no shutdown
R3(config)# interface gi0/0
R3(config-if)# ip address 10.0.13.2 255.255.255.252
R3(config-if)# no shutdown
R3(config)# interface gi0/1
R3(config-if)# ip address 10.0.23.1 255.255.255.252
R3(config-if)# no shutdown
R1(config)# interface gi0/2
R1(config-if)# ip address 10.0.13.1 255.255.255.252
R1(config-if)# no shutdown
R1(config)# ip route 198.51.100.0 255.255.255.0 10.0.12.2
R1(config)# ip route 198.51.100.0 255.255.255.0 10.0.13.2 200
R3(config)# ip route 192.0.2.0 255.255.255.0 10.0.13.1
R3(config)# ip route 198.51.100.0 255.255.255.0 10.0.23.2
R2(config)# ip route 192.0.2.0 255.255.255.0 10.0.12.1
```

`show ip route 198.51.100.0` doit préférer le chemin d’AD 1; après rupture du chemin primaire simulée, route secondaire doit être installée si la route de secours est joignable.

### Dépannage et remise à zéro

Dépannage : confirmez `show ip interface brief`, next-hop directement joignable, masque et route retour. Inspectez `show ip route`; retirez les routes exactement avec `no ip route 198.51.100.0 255.255.255.0 10.0.12.2` et `no ip route 198.51.100.0 255.255.255.0 10.0.13.2 200`, ou restaurez le projet.
