**Niveau de difficulté : Junior**

# Relever et comparer des adresses MAC

## Scénario et objectif

Comparez l’adresse MAC d’un poste, celle de sa destination locale et celle
de la passerelle lors d’un échange routé, sans lire les adresses d’un réseau
réel.

## Rappel minimal

Les MAC identifient les interfaces sur un lien local. Lorsqu’un paquet
traverse un routeur, les adresses IP de bout en bout restent les mêmes dans
ce TP, mais les MAC sont remplacées sur chaque lien.

## Matériel, topologie et adressage

GNS3 ou Packet Tracer avec trois VPCS, deux switchs et un routeur Cisco
simulé : `PC-A — SW1 — R1 — SW2 — PC-B`, avec PC-C aussi relié à SW1.
PC-A `192.0.2.10/24`, PC-C `192.0.2.20/24`, passerelle `.1`; PC-B
`198.51.100.10/24`, passerelle `.1`; R1 `.1` dans chaque LAN. Projet isolé
uniquement.

Dans Packet Tracer, configurez les PC dans **Desktop > IP Configuration**;
les commandes `ip` et captures de lien mentionnées ci-dessous concernent
VPCS/GNS3.

## Étapes

1. Configurez PC-A `ip 192.0.2.10/24 192.0.2.1`, PC-C
   `ip 192.0.2.20/24 192.0.2.1` et PC-B
   `ip 198.51.100.10/24 198.51.100.1`. Configurez R1 :
   ```ios
   R1(config)# interface g0/0
   R1(config-if)# ip address 192.0.2.1 255.255.255.0
   R1(config-if)# no shutdown
   R1(config)# interface g0/1
   R1(config-if)# ip address 198.51.100.1 255.255.255.0
   R1(config-if)# no shutdown
   R1# show ip interface brief
   ```
2. Sur SW1 et SW2, relevez l’adresse MAC apprise après trafic :
   ```ios
   SW1# show mac address-table dynamic
   SW2# show mac address-table dynamic
   R1# show ip arp
   ```
3. Depuis PC-A, pinguez son voisin local `192.0.2.20` et relevez les
   détails du PDU dans Packet Tracer Simulation ou une capture du lien
   virtuel GNS3.
4. Pinguez ensuite `198.51.100.10`. Notez la MAC destination du premier
   lien et comparez-la à la MAC du PC-B observée sur son LAN.
5. Complétez la grille :

   | Trafic observé | MAC destination sur le segment | Interface apprise |
   |---|---|---|
   | PC-A vers PC-C local | MAC de PC-C | port local SW1 |
   | PC-A vers PC-B distant | MAC de R1 G0/0 | port de R1 sur SW1 |
   | R1 vers PC-B | MAC de PC-B | port de PC-B sur SW2 |

## Résultat attendu et livrable

Pour le trafic local, la MAC destination appartient au PC-C. Pour le trafic
routé, le premier segment utilise la MAC de la passerelle; le second utilise
celle de PC-B. Remettez la grille, les sorties MAC/ARP et deux captures ou
vues PDU annotées.

## Dépannage et remise à zéro

Vérifiez les ports, les VLAN, les IP et la route vers le LAN distant.
Attendez l’apprentissage après un ping, puis relancez `show mac
address-table dynamic`. Fermez les captures et arrêtez le projet; n’observez
pas de trames d’un réseau réel.
