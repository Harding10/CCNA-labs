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

![Maquette Packet Tracer réalisée par l'auteur](../../image/P-01/01/1.png)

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
   ![Ping exécuté depuis PC-A dans Packet Tracer](../../image/P-01/01/1.2.png)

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
![Analyse des paquets dans Packet Tracer](../../image/P-01/01/1.3.png)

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

## **[The End]**

<h2 align="center">🧭 Parcours — GNS3 avec Wireshark</h2>

![Topologie GNS3 avec deux VPCS reliés au switch](../../image/P-01/01/2.1.png)

Cette variante utilise exactement le même scénario, la même topologie et les
mêmes adresses que la procédure Packet Tracer : deux VPCS (`PC1` et `PC2`)
reliés au switch `sw1`. Les commandes et observations ci-dessous constituent
la configuration de référence.

### Étape 1 — Construire et configurer

1. Place deux VPCS et le switch `sw1` dans GNS3. Relie `PC1` à `Et0/1` et
   `PC2` à `Et0/2`, puis vérifie les interfaces avec `show interfaces status`.
2. Dans les consoles VPCS, configure les adresses IP :

   ```text
   PC1> ip 192.0.2.10/24
   PC2> ip 192.0.2.20/24
   ```

3. Les ports du switch sont déjà en mode accès sur le VLAN 1 par défaut.
   Vérifie leur état dans la console de `sw1` :

   ```text
   sw1# show interfaces status
   ```

4. Vérifie la connectivité depuis `PC1` :

   ```text
   PC1> ping 192.0.2.20
   ```

### Étape 2 — Capturer le ping

1. Dans GNS3, fais un clic droit sur le lien `PC1 Ethernet0 to sw1 Ethernet0/1`,
   puis choisis **Start capture** pour ouvrir la capture en direct dans
   Wireshark.
2. Dans la barre de filtre d'affichage de Wireshark, saisis :

   ```text
   arp or icmp
   ```

3. Pendant que la capture tourne, lance depuis la console de `PC1` :

   ```text
   PC1> ping 192.0.2.20

   84 bytes from 192.0.2.20 icmp_seq=1 ttl=64 time=1.964 ms
   84 bytes from 192.0.2.20 icmp_seq=2 ttl=64 time=2.257 ms
   84 bytes from 192.0.2.20 icmp_seq=3 ttl=64 time=20.787 ms
   84 bytes from 192.0.2.20 icmp_seq=4 ttl=64 time=2.171 ms
   84 bytes from 192.0.2.20 icmp_seq=5 ttl=64 time=2.292 ms

   PC1>
   ```

4. Arrête la capture ou observe les échanges, puis remplace le filtre par
   `icmp` pour n'afficher que les requêtes et réponses **Echo (ping) request**
   et **Echo (ping) reply**.

![Liste des paquets ICMP dans Wireshark](../../image/P-01/01/2.2.png)

> *Observation relevée :* 20 paquets ICMP sont affichés entre `192.0.2.10` et
> `192.0.2.20`, avec un TTL de 64. Les requêtes et réponses forment des paires;
> par exemple, les paquets 11 et 12.

### Étape 3 — Lire les paquets dans Wireshark

Sélectionne d'abord le paquet **Echo (ping) request** (paquet 11), puis déplie
les sections dans **Packet Details**. Répète l'observation sur le paquet
**Echo (ping) reply** correspondant (paquet 12).

- **Couche 1 — Physique (`Frame 11` / `Frame 12`) :** taille de trame observée
  de **98 octets** (`98 bytes on wire`, `784 bits`). Aucun signal électrique
  ou onde radio n'est visible.
- **Couche 2 — Liaison (`Ethernet II`) :**
  - Paquet 11 (Echo Request) : `Src` = `00:50:79:66:68:00`, `Dst` =
    `00:50:79:66:68:01`, `Type` = `IPv4 (0x0800)`.
  - Paquet 12 (Echo Reply) : `Src` = `00:50:79:66:68:01`, `Dst` =
    `00:50:79:66:68:00`, `Type` = `IPv4 (0x0800)`.
- **Couche 3 — Réseau (`Internet Protocol Version 4`) :**
  - Paquet 11 (Echo Request) : source `192.0.2.10`, destination `192.0.2.20`,
    `Time to Live` = `64`, `Protocol` = `ICMP (1)`.
  - Paquet 12 (Echo Reply) : source `192.0.2.20`, destination `192.0.2.10`,
    `Protocol` = `ICMP (1)`.
- **Couche 3 — ICMP (`Internet Control Message Protocol`) :**
  - Paquet 11 : `Type: Echo (ping) request (8)`, `Code: 0`,
    `Sequence Number (BE): 1`, `[Response frame: 12]`.
  - Paquet 12 : `Type: Echo (ping) reply (0)`, en réponse au paquet 11.
- **Couche 7 — Application :** la commande `ping` déclenche l'échange ICMP
  sans en-tête TCP ou UDP ni numéro de port. ICMP reste un protocole de couche
  réseau.

![Détails ICMP du paquet Echo Request dans Wireshark](../../image/P-01/01/2.3.png)
>
> *Observation relevée :* `Type: Echo (ping) request (8)` et `Code: 0` sont
> visibles; aucune couche TCP ou UDP n'est présente.

![Détails Ethernet et IPv4 du paquet Echo Reply dans Wireshark](../../image/P-01/01/2.4.png)
> *Observation relevée :* les adresses MAC (`00:50:79:66:68:01` →
> `00:50:79:66:68:00`) et IPv4 (`192.0.2.20` → `192.0.2.10`) sont inversées
> pour l'Echo Reply.

La première résolution peut aussi produire une requête ARP diffusée sur le
LAN. Elle sert à trouver la MAC de `PC2` et ne doit pas être confondue avec
l'Echo Request.

### Étape 4 — Vérifier la capture et la table MAC

Vérifie la cohérence entre Wireshark (adresses IP, adresses MAC, types ICMP
`8` à l'aller et `0` au retour) et la table d'adresses MAC dynamique du switch :

```text
sw1# show mac address-table dynamic
          Mac Address Table
-------------------------------------------

Vlan    Mac Address       Type        Ports
----    -----------       --------    -----
   1    0050.7966.6800    DYNAMIC     Et0/1
   1    0050.7966.6801    DYNAMIC     Et0/2
Total Mac Addresses for this criterion: 2
```

La table montre que le switch a appris l'adresse MAC de `PC1` sur `Et0/1` et
celle de `PC2` sur `Et0/2`.

### Synthèse

Ce laboratoire met en relation les observations suivantes :

- ARP permet de découvrir l'adresse MAC correspondant à une adresse IPv4 locale,
- Ethernet transporte la trame entre les deux équipements du réseau local,
- IPv4 identifie les deux postes avec les adresses source et destination,
- ICMP transporte les messages Echo Request et Echo Reply utilisés par `ping`,
- `ping` n'utilise ni TCP ni UDP et ne dépend donc d'aucun numéro de port.

## **[The End]**
