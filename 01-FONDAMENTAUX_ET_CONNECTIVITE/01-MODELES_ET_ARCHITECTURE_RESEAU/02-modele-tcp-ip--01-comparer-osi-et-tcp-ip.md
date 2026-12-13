**Niveau de difficulté : Junior**

# Lab — Comparer les modèles OSI et TCP/IP

## Objectif

Classer les protocoles utilisés dans un test local et dans une requête Web
selon les modèles OSI et TCP/IP.

## Manipulations

1. Réalisez un ping autorisé vers `127.0.0.1`. Associez ICMP à la couche
   Internet du modèle TCP/IP et à la couche réseau OSI.
2. Sur un hôte Linux avec Python 3, lancez `python3 -m http.server 8000
   --bind 127.0.0.1`, puis ouvrez `http://127.0.0.1:8000/` depuis le même
   hôte. Arrêtez le serveur avec Ctrl+C.
3. Si disponible, capturez le trafic loopback avec Wireshark ou
   `sudo tcpdump -ni lo 'tcp port 8000'`. Identifiez HTTP, TCP et IP.
4. Complétez la grille :

| Fonction observée | Exemple | TCP/IP | OSI |
|---|---|---|---|
| Application | HTTP | Application | Application |
| Transport fiable | TCP | Transport | Transport |
| Adressage logique | IPv4/IPv6 | Internet | Réseau |
| Trame locale | Ethernet, si capturée | Accès réseau | Liaison |

## Résultat attendu

Les deux modèles décrivent des fonctions qui se recouvrent, mais ne regroupent
pas toujours les couches de la même façon. Une capture loopback ne prouve pas
le passage sur une trame Ethernet physique.

## Remise

Conservez la grille et une capture ou sortie annotée. Précisez les éléments
non visibles dans votre environnement.

## Atelier pratique GNS3 — Lab — Comparer les modèles OSI et TCP/IP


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
