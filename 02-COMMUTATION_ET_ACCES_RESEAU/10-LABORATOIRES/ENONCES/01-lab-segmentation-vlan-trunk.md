**Niveau de difficulté : Intermédiaire**

# Énoncé — Concevoir une segmentation VLAN redondante

## Objectifs pédagogiques

Réaliser les opérations propres à la notion de ce dossier, expliquer les décisions de commutation/routage et interpréter les preuves observées.

## Prérequis et sécurité

Connaître Ethernet, IPv4 et la navigation IOS utiles au thème. Travailler exclusivement dans Packet Tracer, GNS3 ou une maquette isolée; ne pas relier l’exercice à Internet ou à un réseau de production. Les noms d’interfaces et certaines commandes varient selon le modèle; vérifier leur disponibilité avant usage.

## Topologie et adressage

Deux switches L2, quatre PC, routeur-on-a-stick ou switch L3; VLAN 10 BUREAU 192.0.2.0/24, VLAN 20 SUPPORT 198.51.100.0/24, GW .1.

## Configuration de départ

Choisir ports/routage; trunks autorisent seulement VLAN 10/20; lien redondant facultatif, STP reste activé.

## Manipulations

1. Dessiner topologie et plan IP. 2. Créer VLAN et ports access. 3. Configurer trunks et passerelles. 4. Vérifier VLAN/MAC/trunk/routes et pings intra/inter-VLAN. 5. Si redondance, vérifier STP puis couper lien de lab. 6. Introduire défaut port/VLAN/IP, diagnostiquer avec preuves puis corriger.

## Vérification et résultats attendus

Réseau sans boucle; VLAN/trunk cohérents; routage fonctionnel; défaut expliqué et corrigé. Simulation isolée uniquement.

## Livrable

Fichier Packet Tracer/GNS3, schéma, tableau d’adressage/ports, configurations, commandes, tests et retour d’expérience.

## Atelier pratique GNS3 — Énoncé — Concevoir une segmentation VLAN redondante


**Scénario :** Deux postes du VLAN 10 doivent rester dans le même domaine L2 à travers un trunk entre deux switches; un VLAN non autorisé sert de panne contrôlée.

### Topologie et mise en place

1. Reliez `PC-A — S1 (IOSvL2) — S2 (IOSvL2) — PC-B` avec port inter-switch `Gi0/0` et ports d’accès `Gi0/1`.
2. Configurez VPCS `192.0.2.10/24` et `192.0.2.20/24`; aucune passerelle n’est requise.

### Configuration IOS / VPCS

```ios
S1(config)# vlan 10
S1(config-vlan)# exit
S1(config)# interface gi0/0
S1(config-if)# switchport mode trunk
S1(config-if)# switchport trunk allowed vlan 10
S1(config)# interface gi0/1
S1(config-if)# switchport mode access
S1(config-if)# switchport access vlan 10
S2(config)# vlan 10
S2(config-vlan)# exit
S2(config)# interface gi0/0
S2(config-if)# switchport mode trunk
S2(config-if)# switchport trunk allowed vlan 10
S2(config)# interface gi0/1
S2(config-if)# switchport mode access
S2(config-if)# switchport access vlan 10
```

`show interfaces trunk` doit lister VLAN 10 et `show vlan brief` les ports d’accès; PC-A pingue PC-B. Retirez temporairement VLAN 10 de la liste autorisée d’un côté : le ping échoue, puis rétablissez-le.

### Dépannage et remise à zéro

Vérifiez l’existence VLAN, trunk, allowed list et ports d’accès aux deux extrémités. Remettez `switchport trunk allowed vlan 10` et restaurez les ports/projet après le test.
