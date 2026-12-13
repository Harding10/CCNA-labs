**Niveau de difficulté : Junior**

# Lab — Observer la résolution ARP

## Objectif

Observer comment un hôte découvre la MAC correspondant à une adresse IPv4
locale avant l'envoi d'une trame.

## Manipulations

1. Dans Packet Tracer, reliez deux PC dans le même VLAN et sous-réseau.
2. Videz la table ARP/voisins si l'outil le permet, puis activez Simulation
   avec ARP et ICMP.
3. Lancez un ping vers l'autre PC.
4. Relevez la requête ARP diffusée, la réponse ARP unicast et le début du
   trafic ICMP.
5. Répétez le ping sans vider le cache et comparez la résolution observée.

## Résultat attendu

ARP résout une IPv4 du lien local en adresse MAC. Il ne résout pas une
adresse située sur un réseau distant : dans ce cas, l'hôte résout la MAC de
sa passerelle.

## Remise

Joignez la séquence ARP/ICMP et une phrase décrivant le rôle du cache.

## Atelier pratique GNS3 — Lab : Observer la résolution ARP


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
