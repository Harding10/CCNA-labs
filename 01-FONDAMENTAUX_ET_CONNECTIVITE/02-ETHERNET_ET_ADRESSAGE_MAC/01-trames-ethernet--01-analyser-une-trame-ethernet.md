**Niveau de difficulté : Junior**

# Analyser une trame Ethernet dans une maquette

## Scénario

Comparez une trame de résolution ARP et une trame ICMP dans un LAN Cisco
isolé. Identifiez les adresses MAC et le protocole encapsulé, puis reliez
ces valeurs aux adresses IP.

## Objectif

Repérer les champs visibles d’une trame Ethernet II sans capturer le trafic
d’un hôte ou d’un réseau externe.

## Matériel, topologie et adressage

Packet Tracer ou GNS3, un switch Cisco simulé et deux VPCS. Topologie
`PC-A — SW1 — PC-B`; PC-A `192.0.2.10/24`, PC-B `192.0.2.20/24`, même
VLAN. Les adresses sont réservées à la documentation.

Dans Packet Tracer, configurez les PC via **Desktop > IP Configuration**;
la syntaxe `ip` est pour les VPCS de GNS3.

## Étapes

1. Dans Packet Tracer, passez en **Simulation** et filtrez ARP et ICMP. Dans
   GNS3, démarrez une capture Wireshark uniquement sur le lien PC-A–SW1 ou
   PC-B–SW1 de votre projet.
2. Configurez les VPCS (`PC-A> ip 192.0.2.10/24`,
   `PC-B> ip 192.0.2.20/24`), puis depuis PC-A lancez
   `ping 192.0.2.20`. Laissez le premier échange ARP apparaître avant ICMP.
3. Ouvrez une trame ARP et une trame ICMP; relevez les champs disponibles :

   | Trame | MAC source | MAC destination | Type / protocole | IP source/destination |
   |---|---|---|---|---|
   | ARP | | | | |
   | ICMP dans Ethernet | | | | |

4. Comparez les MAC source/destination aux ports appris avec
   `SW1# show mac address-table dynamic`.
5. Dans GNS3, si une capture n’affiche pas tous les champs ou si le modèle
   ne permet pas de décoder le paquet, notez exactement la limite; n’inférez
   pas les champs absents.

## Résultat attendu et livrable

La trame Ethernet transporte le protocole indiqué par son champ type; la
trame locale contient les MAC des interfaces du segment, tandis que les IP
indiquent les extrémités logiques du paquet. Remettez la grille et deux
captures ou vues Simulation annotées.

## Dépannage et remise à zéro

Vérifiez IP, masque, VLAN et état des liens virtuels. Si aucune trame
n’apparaît, relancez le ping après avoir activé la capture sur le bon lien.
Arrêtez la capture et la maquette à la fin; ne démarrez pas Wireshark sur une
interface réelle pour cet exercice.
