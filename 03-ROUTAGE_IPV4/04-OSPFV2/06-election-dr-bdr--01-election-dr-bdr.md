**Niveau de difficulté : Avancé**

# Influencer l’élection DR/BDR OSPF

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

> **Environnement sûr :** réaliser ce TP uniquement dans Packet Tracer, GNS3 ou une maquette isolée. Ne connectez pas ces configurations à un réseau de production. Les interfaces `G0/0`/`G0/1` sont des exemples : adaptez-les au matériel.

## Objectifs pédagogiques

Appliquer la priorité OSPF d’interface; prévoir DR et BDR; comprendre que la priorité 0 rend un routeur inéligible et qu’une élection n’est pas préemptive.

## Prérequis

- Connaître les modes IOS utilisateur/privilégié/configuration et l’usage de `show`, `ping` et `traceroute`.
- Disposer de routeurs/switches virtuels et, si indiqué, d’hôtes; relever la version IOS et les noms d’interfaces.
- Partir d’un projet vierge ou sauvegarder un instantané afin de pouvoir revenir à l’état initial.

## Topologie et plan d’adressage

Segment broadcast `10.0.123.0/24`, trois routeurs R1 .1, R2 .2, R3 .3 avec Router IDs `1.1.1.1`, `2.2.2.2`, `3.3.3.3`; aire 0. Priorités voulues R1=100, R2=50, R3=0.

> Les adresses de documentation RFC 5737 éventuellement utilisées dans ce TP sont réservées aux exemples et ne doivent pas être annoncées sur Internet.

## Configuration et observations

1. Configurez OSPF et établissez les voisins sur le même LAN. Sur les interfaces partagées, réglez les priorités avant l’élection initiale:
```ios
R1(config)# interface g0/0
R1(config-if)# ip ospf priority 100
R2(config)# interface g0/0
R2(config-if)# ip ospf priority 50
R3(config)# interface g0/0
R3(config-if)# ip ospf priority 0
```
2. Pour rendre l’expérience déterministe, redémarrez les processus OSPF un par un en environnement isolé (`clear ip ospf process`, confirmer). Vérifiez `show ip ospf neighbor` et `show ip ospf interface g0/0`.
3. Confirmez R1 DR, R2 BDR et R3 inéligible. Passez R1 priorité 1 sans relancer l’élection: notez que le DR actuel ne cède pas immédiatement son rôle. Relancez ensuite le processus pour une nouvelle élection, puis restaurez les priorités voulues.
4. Gardez les Router IDs uniques et comparez les priorités seulement sur les interfaces du même segment broadcast.

## Vérification et résultats attendus

La priorité la plus élevée gagne une nouvelle élection; priorité 0 exclut de l’éligibilité. Le Router ID départage les égalités. Une élection DR/BDR existante ne préempte pas automatiquement un nouveau candidat.

Contrôles utiles selon la plateforme: `show ip interface brief`, `show ip route`, `show ip protocols`, `show ip arp`, `ping` et `traceroute`. Notez les différences entre IOS réel, IOSv et Packet Tracer plutôt que de conclure à une erreur si une commande n’est pas implémentée.

## Livrable

Un tableau Router ID/priorité/rôle avant et après redémarrage de processus, plus une explication de la non-préemption.

## Atelier pratique GNS3 — Influencer l’élection DR/BDR OSPF


**Scénario :** Trois routeurs du même réseau Ethernet forment une adjacence OSPF broadcast; identifiez les voisins et, pour l’élection, le DR/BDR.

### Topologie et mise en place

1. Connectez R1, R2 et R3 à un même switch IOSvL2 (même VLAN), sur `Gi0/0`; attribuez respectivement `10.0.123.1/24`, `.2/24`, `.3/24`.
2. Définissez des Router IDs uniques et activez OSPF aire 0 sur le réseau partagé.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 10.0.123.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# router ospf 1
R1(config-router)# router-id 1.1.1.1
R1(config-router)# network 10.0.123.0 0.0.0.255 area 0
R1(config)# end
R2(config)# interface gi0/0
R2(config-if)# ip address 10.0.123.2 255.255.255.0
R2(config-if)# no shutdown
R2(config)# router ospf 1
R2(config-router)# router-id 2.2.2.2
R2(config-router)# network 10.0.123.0 0.0.0.255 area 0
R3(config)# interface gi0/0
R3(config-if)# ip address 10.0.123.3 255.255.255.0
R3(config-if)# no shutdown
R3(config)# router ospf 1
R3(config-router)# router-id 3.3.3.3
R3(config-router)# network 10.0.123.0 0.0.0.255 area 0
```

`show ip ospf neighbor` doit montrer les autres routeurs en FULL; `show ip ospf interface gi0/0` identifie le type broadcast et les rôles. Pour DR/BDR déterministes, configurez priorités avant `clear ip ospf process` (confirmez le prompt) dans cette maquette.

### Dépannage et remise à zéro

Vérifiez même subnet/VLAN, aire et Router IDs; `show ip ospf interface brief`/`show ip protocols` aident à isoler l’écart. Supprimez `router ospf 1` sur chaque routeur et restaurez les adresses si nécessaire.
