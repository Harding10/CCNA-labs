**Niveau de difficulté : Junior**

# Lab — Relier les couches OSI à un échange réseau

## Scénario

Tu dois expliquer ce qui se passe réellement quand un poste envoie un ping à
un autre poste du même réseau local. Au lieu d'apprendre les couches OSI par
cœur, tu vas capturer les paquets et associer chaque information observée à
sa fonction réseau.

## Objectifs

- Distinguer une trame Ethernet, un paquet IPv4 et un message ICMP.
- Relever les adresses MAC et IPv4 de la source et de la cible.
- Associer les observations aux couches OSI sans prétendre voir des éléments
  que la capture ne montre pas.
- Expliquer pourquoi l'utilitaire `ping` n'implique pas l'usage de TCP ou UDP.

## Matériel

Choisis **un seul** environnement :

- **Packet Tracer** : deux PC dans le même LAN et le mode **Simulation**.
- **GNS3** : deux VPCS reliés à un switch IOSvL2, et Wireshark pour ouvrir la
  capture d'un lien.

Dans les deux cas, utilise uniquement cette maquette de laboratoire. Le test
ne nécessite ni routeur, ni accès Internet, ni réseau réel.

## Topologie et adressage

```text
PC-A / VPCS-A                                  PC-B / VPCS-B
192.0.2.10/24 ───── Gi0/0  SW1  Gi0/1 ───── 192.0.2.20/24
                         VLAN 1
```

Les deux postes sont dans le même sous-réseau `192.0.2.0/24`. Aucune passerelle
n'est nécessaire pour ce ping local.

## Étape 1 — Construire et vérifier la maquette

### Packet Tracer

1. Place deux PC et un switch 2960.
2. Relie PC-A et PC-B à deux ports d'accès du switch avec des câbles Ethernet.
3. Dans **Desktop > IP Configuration**, configure :
   - PC-A : adresse `192.0.2.10`, masque `255.255.255.0`.
   - PC-B : adresse `192.0.2.20`, masque `255.255.255.0`.
4. Laisse la passerelle vide. Vérifie que les liens sont actifs.

### GNS3

1. Place deux VPCS et un switch IOSvL2; relie PC-A à `Gi0/0` et PC-B à
   `Gi0/1`. Vérifie les noms de ports avec `show interfaces status`.
2. Dans les consoles VPCS, saisis :

   ```text
   PC-A> ip 192.0.2.10/24
   PC-B> ip 192.0.2.20/24
   ```

3. Configure les ports du switch dans la console IOS :

   ```text
   SW1# configure terminal
   SW1(config)# interface range gi0/0 - 1
   SW1(config-if-range)# switchport mode access
   SW1(config-if-range)# switchport access vlan 1
   SW1(config-if-range)# no shutdown
   SW1(config-if-range)# end
   SW1# show interfaces status
   SW1# show mac address-table dynamic
   ```

   Si ton image n'accepte pas `interface range`, configure `Gi0/0` et `Gi0/1`
   séparément. Vérifie que les ports sont actifs.

4. Depuis PC-A, lance `ping 192.0.2.20`. Continue seulement si le ping reçoit
   des réponses. Si le premier ping perd un paquet pendant l'apprentissage ARP,
   relance-le une fois.

## Étape 2 — Capturer le ping

### Dans Packet Tracer

1. Passe du mode **Realtime** au mode **Simulation**.
2. Dans **Edit Filters**, garde les événements **ARP** et **ICMP** visibles.
   ARP sert à trouver l'adresse MAC de PC-B; ICMP porte les requêtes/réponses
   du ping.
3. Depuis PC-A, envoie un ping vers `192.0.2.20`.
4. Utilise **Capture/Forward** pour faire avancer les événements un par un.
   Ouvre les détails d'un événement ICMP Echo Request puis d'un Echo Reply.

### Dans GNS3 avec Wireshark

1. Fais un clic droit sur le lien **PC-A–SW1**, puis choisis **Start capture**.
   Choisis le profil Ethernet proposé par GNS3 et ouvre la capture dans
   Wireshark.
2. Dans Wireshark, saisis le filtre d'affichage :

   ```text
   arp or icmp
   ```

   Il laisse visibles la résolution ARP et les paquets ICMP. Pour examiner
   uniquement les pings ensuite, utilise `icmp`.
3. Dans la console de PC-A, lance :

   ```text
   PC-A> ping 192.0.2.20
   ```

4. Attends les réponses, puis arrête la capture dans GNS3/Wireshark. Sélectionne
   un paquet **Echo (ping) request**, puis le paquet **Echo (ping) reply**
   correspondant. Si aucun paquet n'apparaît, vérifie que tu captures le lien
   PC-A–SW1 et pas l'interface loopback de ton ordinateur.

## Étape 3 — Lire un Echo Request couche par couche

Dans Packet Tracer, consulte les détails de l'événement. Dans Wireshark,
sélectionne l'Echo Request et déplie les sections dans **Packet Details**.

### 1 — Physique : lien et support

Observe le lien Ethernet actif dans la maquette et l'interface où la capture a
été faite. Wireshark peut indiquer la longueur de la trame capturée et des
métadonnées d'interface.

**Limite importante :** cette capture ne montre pas les signaux électriques
sur le câble ni les ondes radio. N'écris pas que tu as observé les bits ou le
signal physique.

### 2 — Liaison : trame Ethernet

Déplie **Ethernet II**, puis relève :

- **Source (Src)** : la MAC de PC-A/VPCS-A.
- **Destination (Dst)** : la MAC de PC-B/VPCS-B.
- **Type** : IPv4 (`0x0800`) pour la trame qui transporte le ping.

La MAC destination attendue est celle de PC-B, car les deux postes sont dans
le même réseau local. Une première résolution peut montrer séparément une
requête ARP diffusée sur le LAN; elle ne remplace pas l'Echo Request.

### 3 — Réseau : paquet IPv4

Déplie **Internet Protocol Version 4**, puis relève :

- **Source** : `192.0.2.10`.
- **Destination** : `192.0.2.20`.
- **TTL** : note la valeur présentée dans ta capture; elle dépend du système
  qui a généré le paquet.
- **Protocol** : ICMP (`1`).

### 3 — Réseau : message ICMP

Déplie **Internet Control Message Protocol**, puis relève :

- sur l'aller, **Type 8 — Echo (ping) request**;
- sur le retour, **Type 0 — Echo (ping) reply**.

Dans cet échange, il n'y a pas d'en-tête TCP ou UDP : il n'y a donc pas de
numéro de port à relever.

### 7 — Application : outil de test

L'action lancée par l'utilisateur est l'utilitaire `ping`. Il demande au
système d'envoyer des messages ICMP et d'afficher les réponses. Dans cette
capture, `ping` est l'outil d'application à l'origine du test; le protocole
visible dans les paquets est ICMP, associé à la couche réseau dans ce modèle.

## Étape 4 — Compléter le tableau de remise

Remplace les éléments entre crochets par les valeurs de **ta propre maquette
et de ta capture**. Si ton outil n'affiche pas une information, écris
« non visible » au lieu de l'inventer.

| Élément observé | Couche OSI associée | Preuve relevée dans la maquette/capture |
|---|---|---|
| Lien et interface de capture | 1 — Physique | Lien PC-A–SW1 actif; capture sur ce lien. Aucun signal électrique/radio brut observé. |
| Trame et adresses MAC | 2 — Liaison | Ethernet II : MAC Src `[MAC de PC-A]`, MAC Dst `[MAC de PC-B]`, type `[IPv4 / 0x0800]`. |
| Paquet IPv4 | 3 — Réseau | Src `[192.0.2.10]`, Dst `[192.0.2.20]`, TTL `[valeur observée]`, Protocol `[ICMP / 1]`. |
| Echo Request | 3 — Réseau | ICMP `[Type 8]`, source `[192.0.2.10]`, destination `[192.0.2.20]`. |
| Echo Reply | 3 — Réseau | ICMP `[Type 0]`, source `[192.0.2.20]`, destination `[192.0.2.10]`. |
| Application de test | 7 — Application | Utilitaire `ping`, lancé depuis `[PC-A/VPCS-A]`. |
| TCP/UDP | Non utilisé dans cet échange | Aucun en-tête TCP/UDP ni numéro de port dans le paquet ICMP sélectionné. |

Ajoute les deux MAC relevées dans ta capture. Tu peux aussi les comparer avec
`show mac address-table dynamic` sur SW1, mais cette commande confirme le port
où le switch a appris une MAC; elle ne remplace pas le détail Ethernet du paquet.

## Étape 5 — Écrire la conclusion

Rédige une phrase en t'appuyant sur tes observations. Exemple à adapter :

> Les couches OSI sont un modèle logique pour classer les fonctions observées :
> l'outil `ping` déclenche le test, IPv4 transporte les adresses source et
> destination, ICMP fournit Echo Request/Reply et Ethernet livre la trame entre
> les MAC du LAN; ces couches ne sont pas des appareils distincts empilés dans
> la maquette.

## Résultat attendu

- PC-A et PC-B sont dans le même sous-réseau et le ping réussit.
- La capture permet d'identifier Ethernet II, IPv4, ICMP Echo Request et Echo
  Reply.
- Les adresses MAC et IP correspondent aux deux postes.
- Aucun numéro de port TCP/UDP n'est attribué au paquet ICMP.
- Le compte rendu distingue les champs réellement visibles des caractéristiques
  physiques que Wireshark ne montre pas.

## Dépannage

| Problème | Vérification |
|---|---|
| Le ping échoue | Vérifie les deux adresses, le masque `/24`, les câbles et l'état des ports du switch. |
| Le ping fonctionne mais la capture est vide | Vérifie que la capture démarre sur le lien PC-A–SW1 avant d'envoyer le ping. |
| Tu ne vois que des paquets ICMP | Remplace temporairement le filtre par `arp or icmp`; ARP peut déjà être dans le cache. |
| La MAC destination n'est pas celle attendue | Vérifie que les deux adresses sont dans le même sous-réseau et que tu lis l'Echo Request, pas la requête ARP. |
| Wireshark n'affiche pas le signal physique | C'est normal : une capture de paquets n'est pas une mesure électrique ou radio. |

## À rendre

1. Le tableau complété avec les valeurs réellement observées.
2. Une capture annotée ou des événements Packet Tracer équivalents.
3. La phrase de conclusion et une courte explication de toute différence
   observée par rapport aux valeurs attendues.

## Atelier pratique GNS3 — Refaire la capture

Si tu as commencé dans Packet Tracer, reproduis l'échange dans GNS3 avec deux
VPCS, SW1 IOSvL2 et Wireshark en suivant les étapes ci-dessus. Capture sur le
lien PC-A–SW1, puis compare les adresses MAC/IP et les types ICMP avec ton
premier résultat. GNS3 et VPCS ne simulent pas les signaux physiques d'un câble.

Pour revenir à l'état initial, arrête la capture et la maquette. Aucune
configuration de routeur ni aucun changement à un réseau réel n'est nécessaire.
