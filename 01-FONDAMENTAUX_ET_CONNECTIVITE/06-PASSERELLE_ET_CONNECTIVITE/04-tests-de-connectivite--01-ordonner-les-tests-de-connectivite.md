**Niveau de difficulté : Junior**

# Lab — Ordonner les tests de connectivité

## Objectif

Utiliser une progression de tests qui réduit le périmètre à diagnostiquer.

## Scénario

Un poste ne peut pas accéder à un serveur distant. Utilisez une maquette
isolée avec un PC, un switch, un routeur et un serveur situé dans un autre
sous-réseau.

## Manipulations

Exécutez et notez les tests dans cet ordre :

1. État de l'interface et configuration IP du PC.
2. Ping de sa propre passerelle.
3. Ping d'un hôte local connu, si disponible.
4. Ping de l'adresse IP du serveur distant.
5. `tracert` sous Windows ou `traceroute` sous Linux/macOS, si l'outil et la
   maquette le permettent.
6. Vérification des interfaces et routes du routeur.

Un échec de ping peut être dû au filtrage ICMP; validez le service avec
l'outil correspondant avant de conclure à une panne totale.

## Résultat attendu

Les tests locaux valident le lien et le segment; le test de passerelle
valide le premier saut; les tests distants dépendent du routage et du chemin
de retour.

## Remise

Remettez une chronologie des tests et expliquez ce que chaque succès/échec
permet d'éliminer ou de suspecter.

## Atelier pratique GNS3 — Lab : Ordonner les tests de connectivité


**Scénario :** Un poste doit joindre sa passerelle puis un hôte distant; observez quand il résout ARP localement et quand il envoie à la MAC du routeur.

### Topologie et mise en place

1. Créez `PC-A — SW1 — R1 — SW2 — PC-B`, deux LANs `192.0.2.0/24` et `198.51.100.0/24`; configurez R1 `.1` sur chaque LAN et deux hôtes `.10`.
2. Activez les interfaces, configurez les VPCS avec leurs passerelles et ajoutez routes statiques aller-retour sur R1 (réseaux connectés directement).

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# interface gi0/1
R1(config-if)# ip address 198.51.100.1 255.255.255.0
R1(config-if)# no shutdown
```

VPCS `ping 192.0.2.1` puis `ping 198.51.100.10`; `show arp` sur IOS et commande `arp`/`show` prise en charge par VPCS révèlent voisins locaux. Capture GNS3 sur le lien pour ICMP/ARP.

### Dépannage et remise à zéro

Dépannage : testez dans l’ordre IP locale, passerelle, interface routeur et adresse distante; vérifiez `show ip route`, `show ip arp`, `show interfaces`. Videz le cache VPCS par `clear arp` si supporté ou redémarrez son nœud.
