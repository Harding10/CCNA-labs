**Niveau de difficulté : Junior**

# Lab — Tester la connectivité dans un même LAN

## Objectif

Valider successivement le lien, l'adressage local et la communication entre
deux hôtes du même sous-réseau.

## Manipulations

1. Réalisez le [premier ping local](../../07-ARP_ET_ICMP/04-PING/01-ping-local.md).
2. Relevez les voyants et l'état des ports switch.
3. Affichez les paramètres IP et vérifiez que les hôtes utilisent le même
   préfixe et des adresses distinctes.
4. Testez le ping dans les deux sens.
5. Si un test échoue, vérifiez une étape à la fois : câble, interface, VLAN,
   IP/masque, puis cache ARP.

## Résultat attendu

Deux hôtes dans le même VLAN et sous-réseau peuvent communiquer via le switch
sans routeur. Le ping est un test ICMP et peut être filtré par le pare-feu
d'un système réel.

## Remise

Conservez le schéma, les paramètres IP, les tests et la première étape qui
échoue dans un cas de panne.

## Atelier pratique GNS3 — Lab : Tester la connectivité dans un même LAN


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
