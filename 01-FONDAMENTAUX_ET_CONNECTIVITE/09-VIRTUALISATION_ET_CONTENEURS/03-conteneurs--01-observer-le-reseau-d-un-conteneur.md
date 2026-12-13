**Niveau de difficulté : Intermédiaire**

# Observer l’équivalent réseau d’un terminal virtualisé

## Scénario

Un conteneur de test doit rester dans un segment isolé. Comme Packet Tracer
et GNS3 ne modélisent pas les espaces réseau d’un moteur de conteneurs,
utilisez un VPCS comme terminal IP de substitution et observez ce que la
maquette Cisco permet réellement de vérifier.

## Rappel minimal

Un conteneur peut disposer d’une interface et d’une adresse dans un réseau
virtuel; le moteur et son mode réseau déterminent l’accès à l’hôte et aux
autres réseaux. Le VPCS ci-dessous ne simule ni conteneur, ni moteur Docker,
ni NAT de conteneur.

## Matériel, topologie et adressage

GNS3 ou Packet Tracer, un switch Cisco simulé, deux VPCS. Reliez PC-A à
S1 Fa0/1 et PC-B à S1 Fa0/2. Les deux appartiennent au VLAN 30 et utilisent
`192.0.2.0/24` : PC-A `.10`, PC-B `.20`; aucune passerelle n’est requise.

Dans Packet Tracer, utilisez deux PC et configurez-les via **Desktop > IP
Configuration**; la syntaxe VPCS des étapes est réservée à GNS3.

## Étapes

1. Configurez les VPCS :
   ```text
   PC-A> ip 192.0.2.10/24
   PC-B> ip 192.0.2.20/24
   PC-A> show ip
   ```
2. Sur S1, créez le VLAN et affectez les deux ports :
   ```ios
   SW1(config)# vlan 30
   SW1(config-vlan)# name TERMINAUX-LAB
   SW1(config)# interface range gi0/0 - 1
   SW1(config-if-range)# switchport mode access
   SW1(config-if-range)# switchport access vlan 30
   SW1(config-if-range)# no shutdown
   SW1# show vlan brief
   ```
   Adaptez les ports à ceux réellement câblés.
3. Depuis PC-A, lancez `ping 192.0.2.20`, puis relevez la table avec
   `SW1# show mac address-table dynamic`.
4. Pour vérifier l’isolation, créez VLAN 40 (`vlan 40`, `name TEST-ISO`),
   affectez temporairement PC-B à ce VLAN avec
   `switchport access vlan 40` et relancez le ping. Notez le résultat, puis
   remettez immédiatement le port dans le VLAN 30.
5. Comparez les observations — adresse, VLAN, MAC apprise, connectivité —
   avec les éléments qu’il faudrait inspecter dans un moteur de conteneurs;
   ne prétendez pas que la maquette a exécuté un conteneur.

## Résultat à vérifier et livrable

Les hôtes communiquent dans le VLAN 30, cessent de communiquer quand PC-B
passe au VLAN 40, puis communiquent de nouveau après restauration. Remettez
les sorties `show ip`, `show vlan brief`, la table MAC et un tableau
« observation Cisco / notion de conteneur illustrée / limite ».

## Dépannage et remise à zéro

Vérifiez le câblage, les interfaces, le VLAN d’accès et les adresses. Pour
réinitialiser, remettez le port de PC-B dans le VLAN 30, rétablissez ses
paramètres IP et vérifiez le ping. Arrêtez le projet. Aucun conteneur, hôte
Linux local ni service externe n’est utilisé.
