**Niveau de difficulté : Junior**

# Lab — Relier les couches OSI à un échange réseau

## Objectif

Cette fiche présente une maquette de référence, son plan d’adressage et les
réglages nécessaires. Chaque personne doit obtenir la même configuration,
puis observer le même échange `ping` dans Packet Tracer ou dans GNS3 avec
Wireshark.

Les deux postes utiliseront les adresses de documentation suivantes :

| Poste | Adresse IPv4 | Masque |
|---|---|---|
| PC-A | `192.0.2.10` | `255.255.255.0` |
| PC-B | `192.0.2.20` | `255.255.255.0` |

Ils appartiennent au même réseau local. Les adresses `192.0.2.10` et
`192.0.2.20` sont utilisées uniquement comme valeurs de référence.

<h2 align="center">🧭 Parcours — Packet Tracer</h2>

![Maquette Packet Tracer réalisée par l'auteur](../../image/01/1.png)

Reproduis cette topologie : deux PC reliés au même switch, PC-A en
`192.0.2.10/24` et PC-B en `192.0.2.20/24`. Les captures insérées dans cette
partie montrent le montage de référence et les manipulations.

### Étape 1 — Construire et configurer

1. Place deux PC et un switch 2960.
2. Relie PC-A et PC-B à deux ports du switch avec des câbles Ethernet.
3. Dans **Desktop > IP Configuration**, configure :
   - PC-A : IP `192.0.2.10`, masque `255.255.255.0`;
   - PC-B : IP `192.0.2.20`, masque `255.255.255.0`.
4. Laisse la passerelle vide et vérifie que les deux liens sont actifs.
5. Depuis PC-A, ouvre **Desktop > Command Prompt** et lance :

   ```text
   ping 192.0.2.20
   ```
   ![Ping exécuté depuis PC-A dans Packet Tracer](../../image/01/1.2.png)

   Si le premier essai perd un paquet, relance le ping une fois.

### Étape 2 — Observer le ping en simulation

1. Passe du mode **Realtime** au mode **Simulation**.
2. Ouvre **Edit Filters** et garde **ARP** et **ICMP** visibles.
3. Depuis PC-A, envoie de nouveau `ping 192.0.2.20`.
4. Appuie sur **Capture/Forward** pour suivre les événements.
5. Ouvre l'événement **ICMP Echo Request**, puis **Echo Reply**. Note les
   informations affichées; certaines valeurs peuvent ne pas être détaillées
   par Packet Tracer.

### Étape 3 — Relier les observations aux couches OSI
![Analyse des paquets dans Packet Tracer](../../image/01/1.3.png)

Suis ces repères dans les détails des événements :

- **Couche 1 — Physique :** observe que les liens Ethernet sont actifs. Le
  simulateur ne montre pas de signal électrique brut.
- **Couche 2 — Liaison :** relève les MAC source et destination de la trame si
  elles sont affichées. Le champ EtherType peut indiquer IPv4 (`0x0800`).
- **Couche 3 — Réseau :** relève l'IPv4 source `192.0.2.10`, la destination
  `192.0.2.20`, le TTL si visible et le protocole ICMP (`1`).
- **Couche 3 — ICMP :** relève le type 8 pour Echo Request et le type 0 pour
  Echo Reply.
- **Couche 7 — Application :** l'utilisateur lance le test avec l'utilitaire
  `ping`. `ping` est ici l'application qui génère l'échange. Dans le modèle
  OSI, les paquets échangés restent toutefois des messages ICMP de couche 3,
  sans TCP, UDP ni numéro de port.



<h2 align="center">🧭 Parcours — GNS3 avec Wireshark</h2>

Cette variante utilise exactement le même scénario, la même topologie et les
mêmes adresses que la procédure Packet Tracer : deux VPCS reliés au switch
SW1 IOSvL2. Les commandes ci-dessous constituent la configuration de référence.

### Étape 1 — Construire et configurer

1. Place deux VPCS et un switch IOSvL2. Relie PC-A à `Gi0/0` et PC-B à
   `Gi0/1`; vérifie les noms de ports avec `show interfaces status`.
2. Dans les consoles VPCS, saisis :

   ```text
   PC-A> ip 192.0.2.10/24
   PC-B> ip 192.0.2.20/24
   ```

3. Dans la console de SW1, configure les deux ports :

   ```text
   SW1# configure terminal
   SW1(config)# interface range gi0/0 - 1
   SW1(config-if-range)# switchport mode access
   SW1(config-if-range)# switchport access vlan 1
   SW1(config-if-range)# no shutdown
   SW1(config-if-range)# end
   SW1# show interfaces status
   ```

   Si l'image n'accepte pas `interface range`, configure `Gi0/0` et `Gi0/1`
   séparément.

4. Vérifie le ping depuis PC-A :

   ```text
   PC-A> ping 192.0.2.20
   ```

   Continue lorsque le ping répond. Si le premier essai perd un paquet pendant
   l'apprentissage ARP, relance-le une fois.

### Étape 2 — Capturer le ping

1. Dans GNS3, fais un clic droit sur le lien **PC-A–SW1**, puis choisis
   **Start capture**. Ouvre la capture dans Wireshark.
2. Dans le filtre d'affichage, saisis :

   ```text
   arp or icmp
   ```

   Ce filtre affiche la résolution ARP et les paquets ICMP.
3. Pendant la capture, relance :

   ```text
   PC-A> ping 192.0.2.20
   ```

4. Arrête la capture. Sélectionne un paquet **Echo (ping) request**, puis
   l'**Echo (ping) reply** correspondant. Pour ne garder que les pings, remplace
   le filtre par `icmp`.

### Étape 3 — Lire les paquets dans Wireshark



Sélectionne l'Echo Request, puis déplie les sections dans **Packet Details**.
Répète l'observation sur l'Echo Reply.

- **Couche 1 — Physique :** la capture indique une interface et la taille de
  trame; elle ne montre ni les signaux électriques du câble ni des ondes radio.
- **Couche 2 — Liaison :** dans **Ethernet II**, relève `Src`, `Dst` et
  `Type`. Pour le ping, le type attendu est IPv4 (`0x0800`). La MAC destination
  est celle de PC-B, puisque les deux postes sont dans le même LAN.
- **Couche 3 — Réseau :** dans **Internet Protocol Version 4**, relève source
  `192.0.2.10`, destination `192.0.2.20`, le TTL observé et
  `Protocol: ICMP (1)`.
- **Couche 3 — ICMP :** dans **Internet Control Message Protocol**, relève
  Type 8 pour Echo Request et Type 0 pour Echo Reply.
- **Couche 7 — Application :** l'utilisateur lance le test avec `ping`. Cette
  application génère des messages ICMP, sans en-tête TCP ou UDP ni numéro de
  port. ICMP reste un protocole de couche réseau.

La première résolution peut aussi produire une requête ARP diffusée sur le
LAN. Elle sert à trouver la MAC de PC-B et ne doit pas être confondue avec
l'Echo Request.

### Étape 4 — Vérifier la capture

Vérifie que Wireshark contient les requêtes et réponses ICMP, que les
adresses correspondent au plan et que les types sont 8 à l'aller et 0 au
retour. Compare les adresses MAC source et destination avec la table MAC du
switch :

```text
SW1# show mac address-table dynamic
```

Cette commande indique sur quels ports le switch a appris les MAC; elle ne
remplace pas les champs observés dans la capture.

Si la capture est vide, vérifie que tu as démarré la capture sur le lien
PC-A–SW1 avant d'envoyer le ping. Si tu ne vois que ICMP, utilise
`arp or icmp`; ARP peut déjà être dans la table des voisins.

Pour revenir à l'état initial, arrête Wireshark et la maquette. Aucune
configuration de routeur supplémentaire n'est nécessaire.

### Synthèse

Ce laboratoire met en relation les observations suivantes :

- ARP permet de découvrir l'adresse MAC correspondant à une adresse IPv4 locale,
- Ethernet transporte la trame entre les deux équipements du réseau local,
- IPv4 identifie les deux postes avec les adresses source et destination,
- ICMP transporte les messages Echo Request et Echo Reply utilisés par `ping`,
- `ping` n'utilise ni TCP ni UDP et ne dépend donc d'aucun numéro de port.
