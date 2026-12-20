**Niveau de difficulté : Intermédiaire**

# Préfixes, masques et correspondance la plus longue

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Convertir /24, /25 et /32 en masques; identifier les adresses appartenant à un préfixe; appliquer le longest-prefix match.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

R1 relié à R2 par 10.0.12.0/30; R2 fournit trois destinations de test (loopbacks) : 192.168.20.10/24, 192.168.20.130/25 et 192.168.20.131/32. Le /25 couvre 192.168.20.128–255; le /32 est l’hôte précis. Utilisez des loopbacks pour rester autonome.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez le lien R1–R2 et sur R2 créez les destinations de test:
```ios
R2(config)# interface loopback0
R2(config-if)# ip address 192.168.20.10 255.255.255.0
R2(config)# interface loopback1
R2(config-if)# ip address 192.168.20.130 255.255.255.128
R2(config)# interface loopback2
R2(config-if)# ip address 192.168.20.131 255.255.255.255
```
2. Sur R1, ajoutez des routes qui se recouvrent, avec le même next-hop:
```ios
R1(config)# ip route 192.168.20.0 255.255.255.0 10.0.12.2
R1(config)# ip route 192.168.20.128 255.255.255.128 10.0.12.2
R1(config)# ip route 192.168.20.131 255.255.255.255 10.0.12.2
```
3. Vérifiez les masques (`/24 = 255.255.255.0`, `/25 = 255.255.255.128`, `/32 = 255.255.255.255`) et interrogez `show ip route 192.168.20.131`, puis `show ip route 192.168.20.140`.
4. Supprimez temporairement la route /32 avec `no ip route 192.168.20.131 255.255.255.255 10.0.12.2`; répétez la recherche. Rétablissez-la ensuite.

## Vérification et résultats attendus

Pour .131, le /32 l’emporte, puis le /25 aurait priorité sur le /24 pour toute adresse de 192.168.20.128/25. Le routeur choisit d’abord le préfixe le plus spécifique; la distance administrative et la métrique départagent des routes vers le même préfixe, pas des préfixes de longueurs différentes.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Un tableau d’adresses de test, préfixes correspondants et route gagnante, avec les masques et sorties de `show ip route`.

## Atelier pratique GNS3 — Préfixes, masques et correspondance la plus longue


**Scénario :** Un routeur doit installer `192.0.2.0/26`; vérifiez l’adresse réseau et le masque réellement configuré.

### Topologie et mise en place

1. Créez `PC-A — R1 — R2 — PC-B`; R1–R2=`10.0.12.0/30` (.1/.2), LANs=`192.0.2.0/24` et `198.51.100.0/24` (.1 passerelles). VPCS : `PC-A> ip 192.0.2.10/24 192.0.2.1`; `PC-B> ip 198.51.100.10/24 198.51.100.1`.
2. Adressez `Gi0/0` LAN et `Gi0/1` transit sur chaque routeur, `no shutdown`; vérifiez les interfaces avant d’ajouter la route.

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
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.192
R1(config-if)# no shutdown
R1# show ip route connected
```

R1 doit annoncer le préfixe connecté `192.0.2.0/26`; calculez réseau/broadcast/plage hôtes avant de configurer VPCS et vérifiez l’adhésion au même sous-réseau.

### Dépannage et remise à zéro

Dépannage : confirmez `show ip interface brief`, next-hop directement joignable, masque et route retour. Inspectez `show ip route`/`show ip route <préfixe>`; retirez les statiques `no ip route ...` avant de restaurer le projet.
