**Niveau de difficulté : Junior**

# Configurer une interface physique routée

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Objectifs pédagogiques

Réaliser les opérations propres à la notion de ce dossier, expliquer les décisions de commutation/routage et interpréter les preuves observées.

## Prérequis et sécurité

Connaître Ethernet, IPv4 et la navigation IOS utiles au thème. Travailler exclusivement dans Packet Tracer, GNS3 ou une maquette isolée; ne pas relier l’exercice à Internet ou à un réseau de production. Les noms d’interfaces et certaines commandes varient selon le modèle; vérifier leur disponibilité avant usage.

## Topologie et adressage

Switch multilayer MLS Fa0/1-R1 G0/0: réseau 10.0.0.0/30 (.1/.2); PC-A derrière MLS, réseau 192.0.2.0/24.

## Configuration de départ

MLS compatible: `ip routing`; Fa0/1 `no switchport`, IP 10.0.0.1/30, `no shutdown`; créer VLAN 10, Fa0/2 access VLAN 10, SVI Vlan10 192.0.2.1/24 `no shutdown`; R1 G0/0 .2/30 et route statique retour vers 192.0.2.0/24 via .1.

## Manipulations

1. Vérifier support de `no switchport` (sinon utiliser routeur IOS).
2. Configurer interfaces et réseau PC via SVI 192.0.2.1/24.
3. Contrôler `show ip interface brief`, `show ip route`.
4. Tester ping voisins et PC, y compris route retour.

## Vérification et résultats attendus

Interfaces up/up; routes connectées/retour présentes; ping bidirectionnel. Un switch L2 peut ne pas supporter `no switchport`/`ip routing`.

## Livrable

Configuration, routes et comparaison port L2 `switchport`/port L3.

## Atelier pratique GNS3 — Configurer une interface physique routée


**Scénario :** Un switch IOSvL2 capable de routage convertit deux ports en interfaces L3 et route entre deux sous-réseaux.

### Topologie et mise en place

1. Créez `PC-A — SW1 (IOSvL2) — PC-B`, raccordez PC-A à `Gi0/0` et PC-B à `Gi0/1`; vérifiez le support de `no switchport` et `ip routing` sur l’image.
2. Configurez VPCS `192.0.2.10/24 192.0.2.1` et `198.51.100.10/24 198.51.100.1`.

### Configuration IOS / VPCS

```ios
SW1(config)# ip routing
SW1(config)# interface gi0/0
SW1(config-if)# no switchport
SW1(config-if)# ip address 192.0.2.1 255.255.255.0
SW1(config-if)# no shutdown
SW1(config)# interface gi0/1
SW1(config-if)# no switchport
SW1(config-if)# ip address 198.51.100.1 255.255.255.0
SW1(config-if)# no shutdown
```

`show ip interface brief` doit indiquer les deux interfaces up/up avec leurs adresses; `show ip route connected` affiche les deux C/L. PC-A pingue sa passerelle et PC-B.

### Dépannage et remise à zéro

Dépannage : vérifiez support `no switchport`, activation `ip routing`, VLAN/access mode retiré, adresses et liens. `default interface gi0/0` et `gi0/1` rétablit les ports; fermez le projet sans enregistrer.
