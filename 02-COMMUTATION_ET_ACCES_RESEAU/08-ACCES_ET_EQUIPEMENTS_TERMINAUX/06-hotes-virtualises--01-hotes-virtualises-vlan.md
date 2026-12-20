**Niveau de difficulté : Intermédiaire**

# Connecter des hôtes simulés à des VLAN

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Scénario et objectif

Deux hôtes virtualisés sont supposés appartenir à des réseaux distincts.
Utilisez des VPCS pour tester l’affectation VLAN et l’isolement de couche 2,
sans modifier les interfaces d’un hyperviseur local.

## Rappel minimal

Un port access affecte un terminal à un seul VLAN. Un hôte virtualisé avec
plusieurs interfaces peut être associé à plusieurs VLAN, mais le VPCS de
ce TP n’émule ni hyperviseur, ni vSwitch, ni interface virtuelle multiple.

## Matériel, topologie et adressage

GNS3 ou Packet Tracer, un switch Cisco simulé et deux VPCS. PC-A sur Gi0/0,
VLAN 10, `192.0.2.10/24`; PC-B sur Gi0/1, VLAN 20, `198.51.100.10/24`.
Aucune passerelle. Les réseaux d’exemple sont réservés à la documentation.

Dans Packet Tracer, utilisez deux PC et configurez-les via **Desktop > IP
Configuration**; les commandes `ip` s’appliquent aux VPCS de GNS3.

## Étapes

1. Configurez les adresses des deux VPCS et relevez-les avec `show ip`.
2. Créez VLAN 10 et 20 et affectez les ports :
   ```ios
   SW1(config)# vlan 10
   SW1(config-vlan)# name VM-A
   SW1(config)# vlan 20
   SW1(config-vlan)# name VM-B
   SW1(config)# interface gi0/0
   SW1(config-if)# switchport mode access
   SW1(config-if)# switchport access vlan 10
   SW1(config)# interface gi0/1
   SW1(config-if)# switchport mode access
   SW1(config-if)# switchport access vlan 20
   SW1(config-if)# no shutdown
   SW1# show vlan brief
   ```
3. Depuis PC-A, lancez `ping 198.51.100.10`; relevez l’échec attendu et
   `show mac address-table dynamic`.
4. Dans la maquette, réaffectez temporairement Gi0/1 à VLAN 10 et donnez à
   PC-B `192.0.2.20/24`. Testez le ping, puis restaurez le VLAN 20 et
   l’adresse de départ.
5. Documentez les commandes qu’un administrateur vérifierait sur un
   vSwitch réel, sans les exécuter sur un hyperviseur.

## Résultat, preuve et limites

La communication est isolée entre VLAN 10/20 et fonctionne dans le même
VLAN. Remettez le schéma, `show vlan brief`, la table MAC et les tests avant,
pendant et après le changement. Les résultats ne valident pas un trunk
d’hyperviseur ou un mode de carte virtuelle.

## Dépannage et remise à zéro

Vérifiez IP, préfixes, ports et VLAN. Restaurez PC-B à
`198.51.100.10/24` en VLAN 20, contrôlez la configuration et arrêtez la
maquette. Aucun hôte local ou réseau partagé n’est modifié.
