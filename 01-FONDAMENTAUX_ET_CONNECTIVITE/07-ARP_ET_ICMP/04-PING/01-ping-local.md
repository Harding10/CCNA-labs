**Niveau de difficulté : Junior**

# Lab 01 — Réussir son premier ping sur un réseau local

## Objectif

Configurer deux PC dans le même réseau et vérifier leur communication avec
`ping`, sans routeur ni configuration avancée. Vous apprendrez à associer
l'adresse IP et le masque à un réseau local, puis à vérifier le résultat.

## Matériel et topologie

Dans Packet Tracer, utilisez deux PC et un commutateur 2960. Reliez chaque PC
à un port du commutateur avec les câbles automatiques.

```text
PC-A ──┐
       ├── SW1
PC-B ──┘
```

| Équipement | Adresse IPv4 | Masque | Passerelle |
|---|---|---|---|
| PC-A | `192.0.2.10` | `255.255.255.0` | aucune |
| PC-B | `192.0.2.11` | `255.255.255.0` | aucune |

Ces adresses sont réservées à la documentation et au laboratoire.

## Étapes

1. Dans **Desktop > IP Configuration**, configurez l'adresse et le masque de
   chaque PC. Laissez la passerelle vide.
2. Attendez que les liens du commutateur soient actifs.
3. Sur PC-A, ouvrez **Desktop > Command Prompt**, puis lancez :

   ```text
   ping 192.0.2.11
   ```

4. Depuis PC-B, lancez à votre tour `ping 192.0.2.10`.
5. Si Packet Tracer propose le mode Simulation, filtrez ARP et ICMP et observez
   la résolution de l'adresse MAC avant l'échange ICMP.

## Résultat attendu

Les deux PC reçoivent des réponses. Le premier essai peut perdre un paquet
pendant la résolution ARP; relancez le ping pour confirmer la connectivité.
Les hôtes sont dans le même `/24`, donc aucun routeur ni passerelle n'est
nécessaire.

## Vérification et remise

- [ ] Le lien de chaque PC vers SW1 est actif.
- [ ] PC-A et PC-B ont des adresses distinctes dans `192.0.2.0/24`.
- [ ] Le ping fonctionne dans les deux sens.
- [ ] Le schéma, la configuration IP et une sortie de ping sont conservés.

Si le ping échoue, vérifiez d'abord le câblage, les adresses, le masque et
l'absence de doublon IP. Ne modifiez qu'un paramètre à la fois, puis retestez.

## Atelier pratique GNS3 — Lab 01 : Réussir son premier ping sur un réseau local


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
