**Niveau de difficulté : Junior**

# Lab — Comparer un échange local et un échange routé

## Objectif

Comparer les adresses IP et MAC utilisées sur le premier lien pour joindre un
hôte du même réseau puis un hôte distant via une passerelle.

## Prérequis

Réussir le [ping local](../04-PING/01-ping-local.md) et le [ping via une
passerelle](../../06-PASSERELLE_ET_CONNECTIVITE/03-CONNECTIVITE_DISTANTE/01-ping-passerelle.md).

## Manipulations

1. Capturez un ping PC-A vers PC-B sur le même LAN.
2. Capturez un ping PC-A vers PC-C dans un sous-réseau distant.
3. Pour chaque échange, relevez IP source/destination et MAC source/destination
   sur le premier lien.
4. Comparez au lien après le routeur si la simulation l'expose.

| Échange | IP destination | MAC destination sur le premier lien |
|---|---|---|
| Vers l'hôte local | PC-B | MAC de PC-B |
| Vers l'hôte distant | PC-C | MAC de la passerelle |

## Résultat attendu

Lors du routage, les adresses IP de bout en bout restent généralement les
mêmes, tandis que les MAC sont réécrites pour chaque lien. Le TTL IPv4 est
décrémenté par le routeur.

## Remise

Joignez la grille et deux captures annotées; indiquez les champs que votre
outil n'a pas exposés.

## Atelier pratique GNS3 — Lab : Comparer un échange local et un échange routé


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
