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
**Scénario :** Deux postes GNS3 doivent communiquer directement sur un même LAN.

### Topologie GNS3

```text
PC-A ──(Gi0/1)── SW1 ──(Gi0/2)── PC-B
```

Utilisez deux VPCS et un IOSvL2. Les adresses restent celles du tableau Packet
Tracer ci-dessus.

### Configuration GNS3

```ios
SW1(config)# interface range gi0/1 - 2
SW1(config-if-range)# description VERS-PC
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# spanning-tree portfast
SW1(config-if-range)# no shutdown
```

Configurez les VPCS :

```text
PC-A> ip 192.0.2.10/24
PC-B> ip 192.0.2.11/24
```

Attendez que les liens soient actifs, puis lancez les tests.

### Vérifications GNS3

- Sur PC-A : `ping 192.0.2.11 -c 4`.
- Sur PC-A : `arp` puis `clear arp` avant un nouveau ping.
- Sur SW1 : `show mac address-table dynamic`.
- Sur PC-A : `ping 192.0.2.99 -c 2` pour observer qu’une adresse absente du
  réseau ne reçoit aucune réponse.

Le premier ping peut être perdu pendant la résolution ARP. Relancez-le sans
changer la configuration pour confirmer la connectivité.

### Dépannage et remise à zéro

Si le ping échoue, vérifiez `show ip` sur les VPCS, `show interfaces status`
sur SW1 et l’absence d’adresses en double. Pour repartir d’un état propre,
arrêtez les nœuds sans les sauvegarder ou effacez la configuration IOS puis
redémarrez SW1.
