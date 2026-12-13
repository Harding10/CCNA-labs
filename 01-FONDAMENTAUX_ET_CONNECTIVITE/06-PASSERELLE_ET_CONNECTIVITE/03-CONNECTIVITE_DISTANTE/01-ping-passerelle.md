**Niveau de difficulté : Junior**

# Lab 02 — Pinguer la passerelle et un autre réseau

## Prérequis

Avoir réussi le [ping entre deux PC du même réseau](../../07-ARP_ET_ICMP/04-PING/01-ping-local.md).

## Objectif et topologie

Ajoutez un routeur à la maquette afin de tester la différence entre un hôte
local, la passerelle par défaut et un hôte situé dans un autre sous-réseau.

```text
PC-A ──┐
       ├── SW1 ── R1 G0/0
PC-B ──┘             G0/1 ── PC-C
```

| Équipement | Adresse IPv4 | Masque | Passerelle |
|---|---|---|---|
| PC-A | `192.0.2.10` | `255.255.255.0` | `192.0.2.1` |
| PC-B | `192.0.2.11` | `255.255.255.0` | `192.0.2.1` |
| R1 G0/0 | `192.0.2.1` | `255.255.255.0` | — |
| R1 G0/1 | `198.51.100.1` | `255.255.255.0` | — |
| PC-C | `198.51.100.10` | `255.255.255.0` | `198.51.100.1` |

Ces adresses sont réservées à la documentation et au laboratoire. Adaptez les
noms d'interfaces à votre routeur.

## Étapes

1. Reliez PC-A, PC-B et R1 G0/0 à SW1. Reliez PC-C directement à R1 G0/1.
2. Configurez les adresses des hôtes et les passerelles selon le tableau.
3. Sur R1, configurez et activez les deux interfaces :

   ```text
   enable
   configure terminal
   interface GigabitEthernet0/0
    ip address 192.0.2.1 255.255.255.0
    no shutdown
   interface GigabitEthernet0/1
    ip address 198.51.100.1 255.255.255.0
    no shutdown
   end
   show ip interface brief
   ```

4. Depuis PC-A, testez dans cet ordre :

   ```text
   ping 192.0.2.11
   ping 192.0.2.1
   ping 198.51.100.10
   ```

5. Notez à quel moment le trafic doit utiliser la passerelle et comparez les
   résultats.

## Résultats attendus

Les trois pings réussissent. PC-B est dans le réseau local; PC-A utilise R1
pour joindre PC-C dans l'autre réseau. Si un ping local réussit mais que le
ping distant échoue, vérifiez les interfaces du routeur, les passerelles des
hôtes et les adresses/maskes des deux côtés.

## À rendre

Fournissez la topologie, les sorties des trois pings et une phrase expliquant
pourquoi la passerelle est nécessaire pour le troisième test.

## Atelier pratique GNS3 — Lab 02 : Pinguer la passerelle et un autre réseau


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
