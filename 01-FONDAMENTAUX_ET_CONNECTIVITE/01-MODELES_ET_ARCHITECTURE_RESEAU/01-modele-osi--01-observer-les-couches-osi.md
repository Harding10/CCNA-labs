**Niveau de difficulté : Junior**

# Lab — Relier les couches OSI à un échange réseau

## Objectif

Capturer un ping entre deux postes du même réseau, puis associer les éléments
observés aux couches OSI. Choisis **un seul** parcours : Packet Tracer ou GNS3.

Les deux postes utiliseront les adresses de documentation suivantes :

| Poste | Adresse IPv4 | Masque |
|---|---|---|
| PC-A | `192.0.2.10` | `255.255.255.0` |
| PC-B | `192.0.2.20` | `255.255.255.0` |

Ils sont dans le même réseau; aucune passerelle ni connexion à un réseau réel
n'est nécessaire.

## Partie 1 — Packet Tracer

![Capture du lab Packet Tracer](../../image/01/1.png)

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

Suis ces repères dans les détails des événements :

- **Couche 1 — Physique :** observe que les liens Ethernet sont actifs. Le
  simulateur ne montre pas de signal électrique brut.
- **Couche 2 — Liaison :** relève les MAC source et destination de la trame si
  elles sont affichées. Le champ EtherType peut indiquer IPv4 (`0x0800`).
- **Couche 3 — Réseau :** relève l'IPv4 source `192.0.2.10`, la destination
  `192.0.2.20`, le TTL si visible et le protocole ICMP (`1`).
- **Couche 3 — ICMP :** relève le type 8 pour Echo Request et le type 0 pour
  Echo Reply.
- **Couche 7 — Application :** note que l'action de test a été lancée avec
  l'utilitaire `ping`. Le protocole transporté est ICMP, pas TCP ou UDP; il
  n'y a donc pas de numéro de port.

Complète le tableau avec les valeurs affichées par Packet Tracer. Écris
« non visible » lorsqu'un champ n'est pas présenté; ne déduis pas une valeur
que tu n'as pas observée.

| Élément observé | Couche OSI | Preuve Packet Tracer |
|---|---|---|
| Lien Ethernet | 1 — Physique | État observé : `[actif / autre]`; aucun signal brut observé |
| Trame et adresses MAC | 2 — Liaison | MAC source `[valeur]`, MAC destination `[valeur]`, type `[valeur ou non visible]` |
| Paquet IPv4 | 3 — Réseau | Source `[valeur]`, destination `[valeur]`, TTL `[valeur ou non visible]`, protocole `[valeur]` |
| Echo Request | 3 — Réseau | Type ICMP `[valeur]` |
| Echo Reply | 3 — Réseau | Type ICMP `[valeur]` |
| Application de test | 7 — Application | `ping 192.0.2.20`, lancé depuis PC-A |
| TCP/UDP | Non utilisé | Aucun en-tête ou port TCP/UDP dans l'échange ICMP |

### Étape 4 — Vérifier et remettre

Vérifie que le ping répond, que les adresses source/destination correspondent
aux deux PC et que tu as distingué les types ICMP aller/retour. Remets le
tableau complété et une capture ou les événements de simulation annotés.

Pour revenir à l'état initial, efface les événements de simulation et laisse
les deux PC et le switch dans leur configuration de départ.

## Partie 2 — GNS3 avec Wireshark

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

![Capture de l'analyse dans Wireshark](../../image/01/1.3.png)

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
- **Couche 7 — Application :** note que l'utilisateur a lancé `ping`. Le
  paquet contient ICMP et non un en-tête TCP ou UDP; aucun numéro de port n'est
  présent.

La première résolution peut aussi produire une requête ARP diffusée sur le
LAN. Elle sert à trouver la MAC de PC-B et ne doit pas être confondue avec
l'Echo Request.

### Étape 4 — Compléter le tableau de remise

Remplace les valeurs entre crochets avec les informations de ta capture.
N'invente pas les champs absents : inscris « non visible ».

| Élément observé | Couche OSI | Preuve Wireshark |
|---|---|---|
| Interface et trame | 1 — Physique | Interface `[nom]`, longueur `[valeur]`; signal brut non observé |
| Trame et adresses MAC | 2 — Liaison | Ethernet II : Src `[MAC PC-A]`, Dst `[MAC PC-B]`, Type `[0x0800]` |
| Paquet IPv4 | 3 — Réseau | Src `[192.0.2.10]`, Dst `[192.0.2.20]`, TTL `[valeur]`, Protocol `[ICMP / 1]` |
| Echo Request | 3 — Réseau | ICMP Type `[8]`, source `[192.0.2.10]`, destination `[192.0.2.20]` |
| Echo Reply | 3 — Réseau | ICMP Type `[0]`, source `[192.0.2.20]`, destination `[192.0.2.10]` |
| Application de test | 7 — Application | `ping 192.0.2.20`, lancé depuis PC-A |
| TCP/UDP | Non utilisé | Aucun en-tête TCP/UDP ou numéro de port dans le paquet ICMP |

Compare les MAC source/destination avec `show mac address-table dynamic` sur
SW1. Cette commande indique sur quels ports le switch a appris les MAC; elle ne
remplace pas les champs observés dans la capture.

### Étape 5 — Vérifier et remettre

Vérifie que Wireshark contient les requêtes et réponses ICMP, que les
adresses correspondent au plan et que les types sont 8 à l'aller et 0 au
retour. Remets le tableau complété, une capture annotée et une courte note sur
les éventuels champs non visibles.

Si la capture est vide, vérifie que tu as démarré la capture sur le lien
PC-A–SW1 avant d'envoyer le ping. Si tu ne vois que ICMP, utilise
`arp or icmp`; ARP peut déjà être dans la table des voisins.

Pour revenir à l'état initial, arrête Wireshark et la maquette. Aucune
configuration de routeur ni aucun changement à un réseau réel n'est nécessaire.
