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
| PC-B | `192.0.2.11` | `255.255.255.0` | Aucune |

Ces adresses sont réservées à la documentation.

## Travail demandé

1. Configurez les deux postes et vérifiez que les liens sont actifs.
2. Depuis PC-A, lancez `ping 192.0.2.11`, puis répétez le test depuis PC-B.
3. Relevez les résultats et expliquez le rôle d'ARP avant le premier échange
   ICMP.
4. Changez temporairement le masque de PC-B en `255.255.255.128`, retestez,
   puis restaurez `255.255.255.0`.
5. Expliquez l'effet du masque et pourquoi la passerelle n'est pas utilisée
   pour le ping local.

## À remettre

Le schéma, les paramètres IP, les résultats des pings avant et après le
changement du masque, et une courte explication.

## Atelier pratique GNS3 — Énoncé — Premier ping et adressage IPv4


**Scénario :** Un poste neuf doit recevoir une adresse d’un LAN de test et joindre sa passerelle après configuration IPv4.

### Topologie et mise en place

1. Ajoutez `R1 (IOSv) — SW1 (IOSvL2) — PC-A (VPCS)`; reliez R1 `Gi0/0` et PC-A à deux ports access du même VLAN.
2. Dans VPCS, demandez `ip 192.0.2.10/24 192.0.2.1` après configuration du routeur.

### Configuration IOS / VPCS

```ios
R1# configure terminal
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# end
R1# show ip interface brief
```

VPCS : `ip 192.0.2.10/24 192.0.2.1`, `show ip`, `ping 192.0.2.1`. Le ping doit répondre et l’interface doit être `up/up`.

### Dépannage et remise à zéro

Vérifiez VLAN, lien, passerelle, masque et `show interfaces gi0/0`; effacez l’adresse avec `default interface gi0/0` ou restaurez le projet non sauvegardé.
