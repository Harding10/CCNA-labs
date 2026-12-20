**Niveau de difficulté : Avancé**

# Empêcher un switch aval de devenir root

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

S1 racine prévue, S1 Fa0/24-S2 Fa0/24 trunk VLAN 10; lien orienté switch aval.

## Configuration de départ

S1 Fa0/24: `spanning-tree guard root`; S1 `spanning-tree vlan 10 root primary`.

## Manipulations

1. Confirmer racine/port avant test.
2. En lab seulement, donner temporairement à S2 une priorité numériquement plus basse.
3. Lire `show spanning-tree inconsistentports` et logs.
4. Restaurer priorité S2; vérifier reprise.

## Vérification et résultats attendus

Root Guard maintient S1 racine et place le port root-inconsistent à la BPDU supérieure; retour automatique après retrait.

## Livrable

Schéma de placement, priorités et états inconsistent avant/après.

## Atelier pratique GNS3 — Empêcher un switch aval de devenir root


**Scénario :** Deux switches IOSvL2 forment un domaine de commutation; observez le rôle/état STP puis appliquez le contrôle de cette leçon uniquement au lien de lab.

### Topologie et mise en place

1. Ajoutez `S1 — S2` (lien `Gi0/0`), créez VLAN 10 sur les deux; connectez PC-A à S1 et PC-B à S2. Utilisez `show spanning-tree vlan 10` avant changement.
2. Configurez le mécanisme de cette leçon sur l’interface de liaison; exemples IOSvL2 :

### Configuration IOS / VPCS

```ios
S1(config)# spanning-tree vlan 10 root primary
S1(config)# interface gi0/0
S1(config-if)# spanning-tree guard root
```
```ios
S1# end
```

`show spanning-tree inconsistentports` reste vide tant qu’aucune BPDU supérieure n’est reçue; `show spanning-tree vlan 10` confirme S1 root.

### Dépannage et remise à zéro

Dépannage : Root Guard s’applique au port où ne doit pas apparaître le root; retirez la condition de test, contrôlez logs/inconsistent ports, puis `no spanning-tree guard root` si nécessaire.
