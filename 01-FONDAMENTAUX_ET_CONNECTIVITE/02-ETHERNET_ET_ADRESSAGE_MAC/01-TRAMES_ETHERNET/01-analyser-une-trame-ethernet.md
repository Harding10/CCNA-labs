**Niveau de difficulté : Junior**

# Lab — Analyser une trame Ethernet

## Objectif

Repérer les champs Ethernet visibles dans une capture locale et distinguer
l'adresse MAC de l'adresse IP.

## Manipulations

Sur votre propre ordinateur ou une maquette autorisée :

1. Démarrez une capture Wireshark sur une interface Ethernet active.
2. Pinguez la passerelle locale pour générer du trafic. Filtrez avec `arp or
   icmp`.
3. Ouvrez une trame Ethernet II et relevez MAC source, MAC destination et le
   type de protocole encapsulé, si Wireshark l'affiche.
4. Ouvrez le paquet IP/ICMP encapsulé et relevez les adresses IP source et
   destination.
5. Comparez une trame ARP et une trame ICMP; notez que les champs internes ne
   sont pas les mêmes.

Ne capturez que le trafic de votre appareil ou d'un environnement pour lequel
vous avez une autorisation.

## Grille

| Capture | MAC source | MAC destination | Contenu ou protocole indiqué |
|---|---|---|---|
| ARP | | | |
| ICMP | | | |

## Résultat attendu

Les MAC identifient les interfaces sur le lien local; les IP identifient les
extrémités logiques du paquet. Pour joindre un réseau distant, les MAC sont
celles du lien courant et non nécessairement celles des hôtes finaux.

## Remise

Joignez deux captures annotées ou les détails de paquets, puis résumez la
différence entre adresse MAC et adresse IP.

## Atelier pratique GNS3 — Lab — Analyser une trame Ethernet


**Scénario :** Deux postes du même VLAN échangent un ping; relevez la preuve concrète liée à l’apprentissage et la transmission Ethernet.

### Topologie et mise en place

1. Dans GNS3, ajoutez `PC-A (VPCS) — SW1 (IOSvL2) — PC-B (VPCS)`, câblez les VPCS sur `Gi0/0` et `Gi0/1` et vérifiez les noms réels avec `show interfaces status`.
2. Dans VPCS, saisissez `ip 192.0.2.10/24` et `ip 192.0.2.20/24`; lancez une capture GNS3 sur le lien seulement si vous devez analyser les champs d’une trame.

### Configuration IOS / VPCS

```ios
SW1# configure terminal
SW1(config)# interface range gi0/0 - 1
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 1
SW1(config-if-range)# no shutdown
SW1(config)# end
SW1# show mac address-table dynamic
```

PC-A `ping 192.0.2.20` reçoit des réponses; `show mac address-table dynamic` apprend les deux MAC sur les ports attendus. Une capture de lien GNS3 montre Ethernet/IP/ICMP selon les détails réellement disponibles.

### Dépannage et remise à zéro

Si le ping échoue, vérifiez `show interfaces status`, même VLAN, masque et table MAC. Fermez la capture, remettez les ports en VLAN initial et arrêtez la maquette; le switch virtuel ne simule pas les caractéristiques physiques du média.
