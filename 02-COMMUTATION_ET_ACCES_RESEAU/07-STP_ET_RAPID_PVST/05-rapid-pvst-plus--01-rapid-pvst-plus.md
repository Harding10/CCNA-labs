**Niveau de difficulté : Intermédiaire**

# Activer Rapid-PVST+ dans une maquette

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

Triangle S1-S2-S3 trunk VLAN 10/20; hôtes dans chaque VLAN.

## Configuration de départ

Sur chaque switch compatible: `spanning-tree mode rapid-pvst`; racine primaire S1 VLAN 10, S2 VLAN 20 facultative.

## Manipulations

1. Vérifier `show spanning-tree summary` et `show spanning-tree vlan 10` / `20`.
2. Tester ping.
3. Couper un lien forwarding, chronométrer rétablissement puis remettre.
4. Comparer rôles par VLAN et noter convergence dépend du simulateur.

## Vérification et résultats attendus

Rapid-PVST actif, racines attendues, chemin alternatif opérationnel, pas de boucle.

## Livrable

Sorties par VLAN, diagramme et chronologie de bascule.

## Atelier pratique GNS3 — Activer Rapid-PVST+ dans une maquette


**Scénario :** Deux switches IOSvL2 forment un domaine de commutation; observez le rôle/état STP puis appliquez le contrôle de cette leçon uniquement au lien de lab.

### Topologie et mise en place

1. Ajoutez `S1 — S2` (lien `Gi0/0`), créez VLAN 10 sur les deux; connectez PC-A à S1 et PC-B à S2. Utilisez `show spanning-tree vlan 10` avant changement.
2. Configurez le mécanisme de cette leçon sur l’interface de liaison; exemples IOSvL2 :

### Configuration IOS / VPCS

```ios
S1(config)# spanning-tree mode rapid-pvst
S1(config)# interface gi0/0
S1(config-if)# no shutdown
S1(config)# end
```
```ios
S1# end
```

`show spanning-tree vlan 10` expose root, rôle, coût et état de port; PC-A/PC-B doivent se joindre après convergence.

### Dépannage et remise à zéro

Dépannage : vérifiez mêmes VLANs, liens et mode STP. Pour une boucle d’essai, gardez la maquette isolée et ne créez pas de boucle de couche 2 hors GNS3; restaurez le projet.
