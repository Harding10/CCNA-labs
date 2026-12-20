**Niveau de difficulté : Junior**

# Raccorder une imprimante réseau dans un VLAN dédié

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Scénario et objectif

Un poste du VLAN utilisateurs doit joindre une imprimante de laboratoire
placée dans le VLAN 40. Configurez son port access et observez la limite
entre la commutation L2 et l’accès inter-VLAN.

## Rappel minimal

Une imprimante se raccorde généralement à un port access du VLAN prévu.
Une adresse IP correcte ne permet pas à elle seule de traverser un autre
VLAN : il faut une passerelle et du routage.

## Matériel, topologie et adressage

Packet Tracer ou GNS3, switch Cisco simulé, deux PC/VPCS. PC-A (poste) sur
`Gi0/0`, `192.0.2.10/24`, VLAN 10. PC-PRN (hôte de substitution) sur
`Gi0/1`, `192.0.2.50/24`, VLAN 40. Aucun routeur ni service d’impression;
maquette isolée.

Dans Packet Tracer, configurez les PC via **Desktop > IP Configuration**;
les commandes `ip` des étapes s’appliquent aux VPCS de GNS3.

## Étapes

1. Configurez les IP sur PC-A et PC-PRN. Dans Packet Tracer, utilisez
   Desktop > IP Configuration; dans VPCS, `ip 192.0.2.10/24` et
   `ip 192.0.2.50/24`.
2. Créez les VLAN et configurez les ports :
   ```ios
   SW1(config)# vlan 10
   SW1(config-vlan)# name UTILISATEURS
   SW1(config)# vlan 40
   SW1(config-vlan)# name IMPRESSION
   SW1(config)# interface gi0/0
   SW1(config-if)# switchport mode access
   SW1(config-if)# switchport access vlan 10
   SW1(config-if)# no shutdown
   SW1(config)# interface gi0/1
   SW1(config-if)# switchport mode access
   SW1(config-if)# switchport access vlan 40
   SW1(config-if)# no shutdown
   SW1(config)# end
   SW1# show vlan brief
   ```
3. Depuis PC-PRN, pinguez `192.0.2.10`. Notez l’échec attendu, puis
   vérifiez les VLAN et les ports avec `show interfaces status`.
4. Pour isoler la cause, remplacez temporairement l’affectation de Gi0/1
   par VLAN 10 et relancez le ping. Rétablissez ensuite le port dans VLAN 40.
5. Expliquez pourquoi ce test vérifie l’accès L2 mais ne valide ni une
   imprimante réelle, ni IPP/JetDirect, ni le routage inter-VLAN.

## Résultat, preuve et limites

Les hôtes ne communiquent pas en VLAN 10/40 sans routeur; le ping réussit
temporairement lorsqu’ils partagent le VLAN 10. Remettez le schéma,
`show vlan brief`, les résultats et le tableau « observation / conclusion ».
VPCS est seulement un substitut IP : aucune file ni impression n’est simulée.

## Dépannage et remise à zéro

Vérifiez IP, masque, câble, état des ports et VLAN d’accès. Restaurez PC-PRN
dans VLAN 40, confirmez `show vlan brief` et arrêtez la maquette. N’utilisez
pas d’imprimante de production et ne modifiez aucun port réel.
