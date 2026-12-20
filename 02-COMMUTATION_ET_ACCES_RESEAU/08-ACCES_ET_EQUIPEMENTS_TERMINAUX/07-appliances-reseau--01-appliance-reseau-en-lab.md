**Niveau de difficulté : Intermédiaire**

# Raccorder une appliance simulée dans un VLAN de transit

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Scénario et objectif

Deux sous-réseaux doivent communiquer via un équipement de couche 3. Utilisez
un routeur Cisco simulé comme appliance de transit, puis relevez les preuves
de couche 2 et de routage. N’utilisez aucune appliance de production.

## Rappel minimal

Une appliance raccordée à un VLAN de transit possède une interface dans ce
segment; la communication vers d’autres réseaux dépend de ses routes et de
la configuration des équipements voisins. Ce TP illustre le transit IP, pas
les fonctions propres à un pare-feu, IDS ou équipement propriétaire.

## Matériel, topologie et adressage

GNS3 ou Packet Tracer : `PC-A — SW1 — R1 — PC-B`; PC-A sur SW1 Gi0/0 et
R1 G0/0 sur SW1 Gi0/1. PC-A
`192.0.2.10/24`, R1 G0/0 `192.0.2.1/24`; R1 G0/1 `198.51.100.1/24`,
PC-B `198.51.100.10/24`. Les deux ports du switch et l’interface LAN de R1
sont dans VLAN 10; toute la maquette reste isolée.

Dans Packet Tracer, configurez les PC via **Desktop > IP Configuration**;
les commandes `ip` ci-dessous sont celles des VPCS sous GNS3.

## Étapes

1. Configurez les deux VPCS :
   ```text
   PC-A> ip 192.0.2.10/24 192.0.2.1
   PC-B> ip 198.51.100.10/24 198.51.100.1
   ```
   Créez VLAN
   10 et placez les ports reliés à PC-A et R1 G0/0 dans ce VLAN :
   ```ios
   SW1(config)# vlan 10
   SW1(config-vlan)# name TRANSIT-LAB
   SW1(config)# interface gi0/0
   SW1(config-if)# switchport mode access
   SW1(config-if)# switchport access vlan 10
   SW1(config-if)# no shutdown
   SW1(config)# interface gi0/1
   SW1(config-if)# switchport mode access
   SW1(config-if)# switchport access vlan 10
   SW1(config-if)# no shutdown
   SW1(config)# end
   ```
   Les ports doivent correspondre au câblage réel de la maquette.
2. Configurez R1 :
   ```ios
   R1(config)# interface g0/0
   R1(config-if)# ip address 192.0.2.1 255.255.255.0
   R1(config-if)# no shutdown
   R1(config)# interface g0/1
   R1(config-if)# ip address 198.51.100.1 255.255.255.0
   R1(config-if)# no shutdown
   R1# show ip interface brief
   R1# show ip route
   ```
3. Depuis PC-A, testez dans l’ordre `ping 192.0.2.1`, puis
   `ping 198.51.100.10`. Vérifiez la table de commutation avec
   `SW1# show mac address-table dynamic`.
4. Arrêtez temporairement G0/1 avec `shutdown`, répétez le test vers PC-B,
   puis restaurez `no shutdown`. Notez les changements dans `show ip
   interface brief` et confirmez le retour du ping.
5. Décrivez quelles preuves seraient nécessaires pour tester un pare-feu
   réel; ne présentez pas le routeur IOS comme un pare-feu équivalent.

## Résultat, preuve et limites

Le ping passerelle réussit; le ping distant réussit lorsque les deux
interfaces de R1 sont actives et échoue pendant l’arrêt de G0/1. Remettez
le schéma, les sorties de routage/état, les tests et les limites de
l’émulation.

## Dépannage et remise à zéro

Vérifiez VLAN, état des interfaces, adresses et passerelles. Restaurez G0/1
avec `no shutdown`, contrôlez `show ip interface brief`, puis arrêtez le
projet. Les réseaux ne doivent pas être reliés à un LAN réel.
