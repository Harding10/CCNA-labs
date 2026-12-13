**Niveau de difficulté : Junior**

# Lab — Lire et comparer une table ARP

## Objectif

Comparer les voisins IPv4 mémorisés avant et après un ping.

## Manipulations

1. Sous Linux, affichez `ip neigh`; sous Windows, utilisez `arp -a`; sur
   Cisco IOS, utilisez `show ip arp`.
2. Notez les entrées avant trafic.
3. Pinguez un hôte local puis une passerelle et affichez à nouveau la table.
4. Associez l'adresse IP, la MAC, l'interface et l'état lorsque la commande
   les fournit.
5. N'effacez les entrées que dans votre propre environnement de laboratoire;
   la syntaxe varie selon l'OS.

## Résultat attendu

Le voisin local et la passerelle peuvent apparaître après les tests. Les
entrées dynamiques expirent et leur état dépend de l'OS; une table vide ne
prouve pas une panne.

## Remise

Remettez les sorties avant/après et identifiez l'entrée associée à la
passerelle.

## Atelier pratique GNS3 — Lab : Lire et comparer une table ARP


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
