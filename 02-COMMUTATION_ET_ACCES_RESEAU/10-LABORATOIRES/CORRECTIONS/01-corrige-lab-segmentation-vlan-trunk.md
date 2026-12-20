**Niveau de difficulté : Intermédiaire**

# Corrigé — Segmenter deux VLAN et dépanner un trunk

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Objectifs pédagogiques

Segmenter deux VLAN, assurer leur routage et localiser un VLAN retiré du trunk
inter-switch.

## Prérequis et sécurité

Connaître Ethernet, IPv4 et la navigation IOS utiles au thème. Travailler exclusivement dans Packet Tracer, GNS3 ou une maquette isolée; ne pas relier l’exercice à Internet ou à un réseau de production. Les noms d’interfaces et certaines commandes varient selon le modèle; vérifier leur disponibilité avant usage.

## Topologie et adressage

Quatre hôtes, S1/S2 et R1 en router-on-a-stick. PC-A/PC-B sont VLAN 10
(`192.0.2.0/24`, passerelle `192.0.2.1`); PC-C/PC-D sont VLAN 20
(`198.51.100.0/24`, passerelle `198.51.100.1`). S1–S2 et S1–R1 sont des
trunks autorisant VLAN 10 et 20.

## Configuration de départ

Créer VLAN 10/20 sur les deux switches, affecter deux ports access par
switch et configurer les deux trunks. R1 fournit les passerelles par deux
sous-interfaces 802.1Q.

## Manipulations

L’état nominal permet les pings entre les hôtes de chaque VLAN et vers leurs
passerelles. Retirer VLAN 20 du trunk S1–S2 : les hôtes VLAN 20 situés sur des
switches différents ne communiquent plus; VLAN 10 reste fonctionnel. La cause
est la liste des VLAN autorisés sur les deux extrémités du trunk. Restaurer
`switchport trunk allowed vlan 10,20` sur les deux ports, puis refaire les
tests.

## Vérification et résultats attendus

Les deux trunks sont actifs et transportent VLAN 10/20; R1 a ses deux
sous-interfaces up; les pings inter-switch des deux VLAN réussissent après
correction. Le VLAN 10 doit rester opérationnel durant la panne VLAN 20.

## Livrable

Schéma final, configs clés, sorties avant-après, matrice des pings. Complète l’énoncé `../ENONCES/01-lab-segmentation-vlan-trunk.md`.

## Atelier pratique GNS3 — Configuration de référence

Reprenez la topologie de l’énoncé : S1/S2 (IOSvL2), R1 (IOSv) et quatre VPCS.
Sur les deux switches, créez VLAN 10 BUREAU et VLAN 20 SUPPORT. Sur S1, réservez
Gi0/0 au trunk S2, Gi0/1 au trunk R1, Gi0/2 à PC-A (VLAN 10) et Gi0/3 à PC-C
(VLAN 20). Sur S2, Gi0/0 est le trunk S1, Gi0/2 relie PC-B (VLAN 10) et Gi0/3
relie PC-D (VLAN 20). Autorisez VLAN 10,20 sur les trois ports trunk.

Sur R1, configurez Gi0/0.10 avec `encapsulation dot1Q 10` et
`192.0.2.1/24`, puis Gi0/0.20 avec `encapsulation dot1Q 20` et
`198.51.100.1/24`. Configurez PC-A/B en `192.0.2.10/24` et
`192.0.2.20/24`, passerelle `192.0.2.1`; configurez PC-C/D en
`198.51.100.10/24` et `198.51.100.20/24`, passerelle `198.51.100.1`.

Vérifiez les pings nominaux dans les deux VLAN. Pour reproduire la panne,
retirez VLAN 20 de la liste autorisée du trunk S1–S2 aux deux extrémités;
seuls les tests VLAN 20 entre switches échouent. Restaurez la liste et
confirmez le retour des pings. Le trunk vers R1 conserve VLAN 10 et 20.
