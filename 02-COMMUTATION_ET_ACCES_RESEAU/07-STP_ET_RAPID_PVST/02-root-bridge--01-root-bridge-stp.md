**Niveau de difficulté : Intermédiaire**

# Choisir le root bridge STP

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

S1-S2-S3 en triangle trunks VLAN 10; objectif S1 racine.

## Configuration de départ

Observer élection initiale, puis S1 `spanning-tree vlan 10 root primary`; S2 facultatif `spanning-tree vlan 10 root secondary`.

## Manipulations

1. Noter Root ID des `show spanning-tree vlan 10`.
2. Configurer S1 racine primaire et vérifier partout.
3. Lire priorité effective et rôle de S2.
4. Couper un lien S1 en lab, vérifier nouvelle racine, rétablir.

## Vérification et résultats attendus

S1 est racine; S2 secondaire; arbre sans boucle. Élection dépend du bridge ID/priorité.

## Livrable

Root IDs/priorités avant-après et justification du placement racine.

## Atelier pratique GNS3 — Choisir le root bridge STP


**Scénario :** Deux switches IOSvL2 forment un domaine de commutation; observez le rôle/état STP puis appliquez le contrôle de cette leçon uniquement au lien de lab.

### Topologie et mise en place

1. Ajoutez `S1 — S2` (lien `Gi0/0`), créez VLAN 10 sur les deux; connectez PC-A à S1 et PC-B à S2. Utilisez `show spanning-tree vlan 10` avant changement.
2. Configurez le mécanisme de cette leçon sur l’interface de liaison; exemples IOSvL2 :

### Configuration IOS / VPCS

```ios
S1(config)# spanning-tree vlan 10 root primary
S2(config)# spanning-tree vlan 10 priority 28672
```
```ios
S1# end
```

`show spanning-tree vlan 10` sur S1 doit annoncer S1 comme root; le port vers S1 est root/designated selon le switch observé. Les VPCS du VLAN 10 échangent des pings.

### Dépannage et remise à zéro

Dépannage : contrôlez VLAN, trunk et coûts/identifiant avec `show spanning-tree vlan 10`. Remettez la priorité initiale ou restaurez le projet.
