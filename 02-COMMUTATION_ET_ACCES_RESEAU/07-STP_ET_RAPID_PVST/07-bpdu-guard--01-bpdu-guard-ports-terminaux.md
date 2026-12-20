**Niveau de difficulté : Avancé**

# Protéger un port edge avec BPDU Guard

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

S1 Fa0/1-PC-A access VLAN 10; S2 sert de source BPDU temporaire uniquement dans maquette isolée.

## Configuration de départ

Fa0/1: `spanning-tree portfast`, `spanning-tree bpduguard enable`.

## Manipulations

1. Vérifier état initial.
2. En maquette isolée, remplacer temporairement PC par S2.
3. Observer err-disabled et journal.
4. Retirer S2; réactiver par `shutdown` puis `no shutdown`; remettre PC.

## Vérification et résultats attendus

BPDU sur port edge déclenche protection; port revient après retrait source et réactivation manuelle.

## Livrable

Chronologie, état/log, preuve de reprise et règle d’affectation des ports protégés.

## Atelier pratique GNS3 — Protéger un port edge avec BPDU Guard


**Scénario :** Deux switches IOSvL2 forment un domaine de commutation; observez le rôle/état STP puis appliquez le contrôle de cette leçon uniquement au lien de lab.

### Topologie et mise en place

1. Ajoutez `S1 — S2` (lien `Gi0/0`), créez VLAN 10 sur les deux; connectez PC-A à S1 et PC-B à S2. Utilisez `show spanning-tree vlan 10` avant changement.
2. Configurez le mécanisme de cette leçon sur l’interface de liaison; exemples IOSvL2 :

### Configuration IOS / VPCS

```ios
S1(config)# interface gi0/1
S1(config-if)# spanning-tree portfast
S1(config-if)# spanning-tree bpduguard enable
```
```ios
S1# end
```

Un VPCS ne produit pas de BPDU : le port reste forwarding. N’utilisez pas S2 comme générateur BPDU sauf si l’image/lab le permet; vérifiez `show spanning-tree interface gi0/1 detail`.

### Dépannage et remise à zéro

Dépannage : PortFast/BPDU Guard uniquement sur un port terminal. Pour rétablir un port err-disabled, retirez la cause et faites `shutdown` puis `no shutdown`; retirez la garde avec `no spanning-tree bpduguard enable`.
