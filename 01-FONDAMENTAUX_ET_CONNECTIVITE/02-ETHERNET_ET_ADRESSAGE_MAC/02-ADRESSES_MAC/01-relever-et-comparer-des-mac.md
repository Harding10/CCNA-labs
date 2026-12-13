**Niveau de difficulté : Junior**

# Lab — Relever et comparer des adresses MAC

## Objectif

Trouver l'adresse MAC d'un poste et observer son usage pour atteindre un
voisin local.

## Manipulations

1. Sous Linux, exécutez `ip link`; sous Windows, `ipconfig /all`; sous macOS,
   `ifconfig`. Relevez l'adresse matérielle de l'interface active.
2. Dans Packet Tracer, ouvrez **Config > FastEthernet** (ou l'interface
   équivalente) et relevez la MAC du PC.
3. Pinguez un autre hôte du même réseau.
4. Dans Simulation/Wireshark, relevez les MAC source et destination de la
   trame et comparez-les aux équipements connus.
5. Répétez vers une passerelle si vous avez une maquette routée. La MAC
   destination locale est alors celle de la passerelle.

## Résultat attendu

La MAC source correspond à l'interface émettrice du lien. La destination est
celle du prochain équipement sur ce lien; elle peut être différente de la MAC
de l'hôte distant visé.

## Remise

Fournissez les adresses relevées, le test utilisé et une capture ou observation
qui relie la MAC source/destination aux interfaces.

## Atelier pratique GNS3 — Lab — Relever et comparer des adresses MAC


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
