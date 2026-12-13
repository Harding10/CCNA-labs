**Niveau de difficulté : Junior**

# Énoncé — Premier ping et adressage IPv4

## Objectif

Configurer deux hôtes d'un même réseau IPv4, réussir un ping, puis expliquer
pourquoi une passerelle n'est pas nécessaire pour cet échange local.

## Maquette

Dans Packet Tracer, reliez PC-A et PC-B à un même switch.

| Hôte | Adresse IPv4 | Masque | Passerelle |
|---|---|---|---|
| PC-A | `192.0.2.10` | `255.255.255.0` | Aucune |
| PC-B | `192.0.2.130` | `255.255.255.0` | Aucune |

Ces adresses sont réservées à la documentation.

## Travail demandé

1. Configurez les deux postes et vérifiez que les liens sont actifs.
2. Depuis PC-A, lancez `ping 192.0.2.130`, puis répétez le test depuis PC-B.
3. Relevez les résultats et expliquez le rôle d'ARP avant le premier échange
   ICMP.
4. Changez temporairement le masque de PC-B en `255.255.255.128`, retestez,
   puis restaurez `255.255.255.0`.
5. Expliquez l'effet du masque et pourquoi la passerelle n'est pas utilisée
   pour le ping local.

## À remettre

Le schéma, les paramètres IP, les résultats des pings avant et après le
changement du masque, et une courte explication.

## Atelier pratique GNS3 — Reproduire le même scénario

**Topologie :** Reliez `PC-A (VPCS) — SW1 (IOSvL2) — PC-B (VPCS)`. Aucun
routeur ni passerelle n’est nécessaire : les deux hôtes sont dans le même
sous-réseau.

**Configuration :**

```text
PC-A> ip 192.0.2.10/24
PC-B> ip 192.0.2.130/24
PC-A> ping 192.0.2.130
PC-B> ping 192.0.2.10
```

Le premier ping peut perdre un paquet pendant la résolution ARP; les suivants
doivent réussir. Changez temporairement le masque de PC-B en `/25`, répétez le
test, puis restaurez `/24`. PC-B considère alors PC-A comme distant et ne peut
pas l’atteindre sans passerelle; le ping échoue.

**À vérifier :** `show ip` sur les deux VPCS; sur SW1,
`show mac address-table dynamic`. Le test porte sur les mêmes deux hôtes,
adresses, masque et absence de passerelle que la maquette Packet Tracer.
