**Niveau de difficulté : Intermédiaire**

# Vérifier l’adressage d’un hôte virtuel dans une maquette Cisco

## Scénario

Un poste virtuel ne joint pas sa passerelle. Relevez les mêmes éléments qu’un
administrateur vérifierait sur une VM — interface, adresse, préfixe et
passerelle — puis localisez la panne sans modifier une machine réelle.

## Rappel minimal

Un hôte a besoin d’une adresse unique, d’un préfixe cohérent et d’une
passerelle joignable pour atteindre un autre réseau. Un VPCS représente ici
un terminal IP; il ne simule ni système d’exploitation invité ni
hyperviseur.

## Matériel, topologie et adressage

Packet Tracer ou GNS3, un VPCS, un switch et un routeur Cisco simulé.
Topologie `PC-A — S1 — R1`. PC-A : `192.0.2.10/24`, passerelle
`192.0.2.1`; R1 G0/0 : `192.0.2.1/24`. Utilisez uniquement cette maquette
isolée.

Dans Packet Tracer, configurez le PC par **Desktop > IP Configuration**;
les commandes VPCS ci-dessous s’appliquent à GNS3.

## Étapes

1. Créez la topologie et configurez PC-A :
   ```text
   PC-A> ip 192.0.2.10/24 192.0.2.1
   PC-A> show ip
   ```
2. Configurez l’interface LAN de R1 :
   ```ios
   R1(config)# interface g0/0
   R1(config-if)# ip address 192.0.2.1 255.255.255.0
   R1(config-if)# no shutdown
   R1# show ip interface brief
   R1# show ip arp
   ```
3. Vérifiez l’état initial avec `PC-A> ping 192.0.2.1`. Notez l’adresse,
   le préfixe et la passerelle affichés par `show ip`.
4. Dans la maquette seulement, remplacez l’adresse du VPCS par
   `192.0.3.10/24` avec la même passerelle, puis relancez le ping. Expliquez
   pourquoi les deux hôtes ne partagent plus le même préfixe.
5. Restaurez `PC-A> ip 192.0.2.10/24 192.0.2.1` et confirmez que le ping
   fonctionne de nouveau.

## Résultat à vérifier et livrable

Le ping réussit avec `192.0.2.10/24`, échoue avec le préfixe erroné, puis
réussit après restauration. Remettez `show ip`, `show ip interface brief`,
les trois résultats du ping et une fiche « symptôme / donnée vérifiée /
conclusion ». Ne copiez pas de données issues d’un poste personnel.

## Dépannage et remise à zéro

Vérifiez d’abord l’état de G0/0, puis adresse, préfixe, passerelle et câble
virtuel. La commande IOS attendue est `show ip interface brief`; si l’image
ne reconnaît pas `g0/0`, relevez son nom avec `show ip interface brief` et
adaptez. À la fin, rétablissez l’adresse initiale et arrêtez la maquette.
Cette activité n’observe pas un hyperviseur réel ni les commandes d’un OS
invité.
