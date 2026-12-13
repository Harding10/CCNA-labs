**Niveau de difficulté : Junior**

# Lab — Relier les couches OSI à un échange réseau

## Objectif

Observer un échange réel et associer les éléments capturés aux couches OSI,
sans apprendre une liste de couches hors contexte.

## Matériel

Packet Tracer en mode Simulation, ou Wireshark/tcpdump sur son propre hôte.
Dans Packet Tracer, utilisez deux PC dans le même LAN. Sur Linux, la variante
locale peut capturer un ping sur l'interface loopback, qui ne transporte pas
de trame Ethernet.

## Manipulations

1. Relevez les adresses IPv4 et MAC des deux PC.
2. Videz les événements de simulation ou la table de voisins, si l'outil le
   permet, puis pinguez l'autre PC.
3. Identifiez dans les détails disponibles : support/lien, trame Ethernet,
   adresses MAC, paquet IP, adresses IP, ICMP Echo Request/Reply et application
   qui déclenche le test.
4. Complétez le tableau. N'affirmez pas avoir observé un champ que l'outil ne
   montre pas.

| Élément observé | Couche OSI à laquelle il est associé | Preuve |
|---|---|---|
| Signal/lien ou interface | 1 — Physique | État du lien ou support |
| Trame et adresses MAC | 2 — Liaison | Détails Ethernet |
| Paquet et adresses IP | 3 — Réseau | Détails IP |
| ICMP Echo | 3 — Réseau | Type ICMP |
| Application de test | 7 — Application | Outil `ping` |

## Résultat attendu

Le ping utilise Ethernet et IP, avec ICMP comme protocole de contrôle. Il
n'utilise pas TCP ou UDP : ne cherchez donc pas de ports de transport dans
cette capture.

## Remise

Joignez la capture ou les événements annotés et le tableau complété. Expliquez
en une phrase pourquoi les couches sont une façon de classer les fonctions,
et non des appareils séparés dans la maquette.

## Atelier pratique GNS3 — Lab — Relier les couches OSI à un échange réseau


**Scénario :** Deux postes du même VLAN échangent un ping; relevez la preuve concrète liée à l’encapsulation/couche décrite par cette leçon.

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
