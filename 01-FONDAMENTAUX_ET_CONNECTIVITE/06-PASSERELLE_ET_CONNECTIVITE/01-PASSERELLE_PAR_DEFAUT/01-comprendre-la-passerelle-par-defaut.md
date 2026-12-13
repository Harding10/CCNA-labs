**Niveau de difficulté : Junior**

# Lab — Comprendre la passerelle par défaut

## Objectif

Comparer la communication locale à la communication vers un autre réseau et
observer quand un hôte utilise sa passerelle.

## Topologie

Utilisez le lab [ping vers une passerelle](../03-CONNECTIVITE_DISTANTE/01-ping-passerelle.md).
PC-A et PC-B sont en `192.0.2.0/24`; PC-C est en `198.51.100.0/24`, derrière
R1.

## Manipulations

1. Depuis PC-A, pinguez PC-B puis PC-C.
2. Affichez la configuration IP de PC-A et relevez sa passerelle.
3. En mode Simulation, examinez la trame du ping vers PC-C : la destination
   MAC sur le premier segment est celle de R1, tandis que l'IP de destination
   reste PC-C.
4. Dans la maquette seulement, retirez la passerelle de PC-A. Répétez les
   tests, puis restaurez `192.0.2.1`.

## Résultat attendu

Le ping vers le voisin local peut fonctionner sans passerelle. Pour joindre
un réseau distant, PC-A envoie la trame au prochain saut, sa passerelle. Une
passerelle configurée ne suffit pas si le routeur n'a pas de route et de
chemin de retour.

## Remise

Remettez les tests avec/sans passerelle et les adresses IP/MAC observées.

## Atelier pratique GNS3 — Lab : Comprendre la passerelle par défaut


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
