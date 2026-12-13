**Niveau de difficulté : Intermédiaire**

# Tester la connectivité entre deux hôtes virtuels simulés

## Scénario

Deux hôtes supposés appartenir au même segment ne communiquent plus après
une modification de segmentation. Reproduisez le diagnostic dans une
maquette Cisco isolée; les VPCS représentent des terminaux IP et non des VM
ou des systèmes invités.

## Rappel minimal

Deux hôtes d’un même sous-réseau et d’un même domaine de couche 2 peuvent
communiquer directement si leur adressage est cohérent. Un changement de
VLAN sépare les domaines de diffusion; il ne simule pas un mode host-only ou
NAT d’hyperviseur.

## Matériel, topologie et adressage

GNS3 ou Packet Tracer, un switch Cisco simulé et deux VPCS. Topologie
`PC-A — S1 — PC-B`, ports `Gi0/0` et `Gi0/1`; VLAN 10; PC-A
`192.0.2.10/24`, PC-B `192.0.2.20/24`. Aucune passerelle.

Dans Packet Tracer, utilisez deux PC et configurez-les via **Desktop > IP
Configuration**; les commandes `ip` sont propres aux VPCS de GNS3.

## Étapes

1. Affectez les adresses aux VPCS et vérifiez-les avec `show ip`.
2. Sur S1, créez VLAN 10 et configurez les deux ports d’accès :
   ```ios
   SW1(config)# vlan 10
   SW1(config-vlan)# name VM-LAB
   SW1(config)# interface range gi0/0 - 1
   SW1(config-if-range)# switchport mode access
   SW1(config-if-range)# switchport access vlan 10
   SW1(config-if-range)# no shutdown
   SW1# show vlan brief
   ```
3. Depuis PC-A, lancez `ping 192.0.2.20`; relevez
   `SW1# show mac address-table dynamic`.
4. Déplacez uniquement Gi0/1 vers VLAN 20 (`vlan 20`, puis
   `switchport access vlan 20`). Relancez le ping et notez l’effet.
5. Restaurez Gi0/1 dans VLAN 10 et confirmez le retour du ping. Expliquez
   pourquoi l’isolement empêche le trafic sans routeur.

## Résultat à vérifier et livrable

Ping réussi dans le VLAN 10, échec entre VLAN 10 et 20 sans passerelle, puis
retour au succès après restauration. Remettez le schéma, `show vlan brief`,
la table MAC avant/après et les trois résultats de ping.

## Dépannage et remise à zéro

Vérifiez les noms des interfaces, leur état, le VLAN d’accès et le préfixe
des deux VPCS. Réaffectez Gi0/1 au VLAN 10, confirmez la connectivité et
arrêtez la maquette. La simulation ne reproduit ni l’hyperviseur ni les
cartes réseau virtuelles des VM.
