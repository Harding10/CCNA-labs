**Niveau de difficulté : Junior**

# Lab — Observer ICMP Echo et les erreurs de destination

## Objectif

Distinguer une requête/réponse ICMP Echo d'un message d'erreur ICMP observé
dans un environnement de laboratoire.

## Manipulations

1. Lancez un ping vers un hôte actif dans Packet Tracer ou sur une machine
   locale qui vous appartient.
2. Filtrez ICMP dans la simulation/capture et relevez Echo Request et Echo
   Reply.
3. Dans une maquette, pinguez une adresse non utilisée d'un réseau directement
   connecté; observez si le système produit une indication de destination
   inaccessible ou seulement un délai d'attente.
4. Notez que le comportement dépend de la plateforme, du filtrage et du
   chemin; ne scannez pas de réseaux tiers.

## Résultat attendu

Echo Request/Reply vérifie une réponse ICMP de bout en bout, pas tous les
services. Un délai d'attente n'identifie pas à lui seul l'endroit de la panne.

## Remise

Remettez deux observations et indiquez les limites du test ICMP.

## Atelier pratique GNS3 — Lab : Observer ICMP Echo et les erreurs de destination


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
