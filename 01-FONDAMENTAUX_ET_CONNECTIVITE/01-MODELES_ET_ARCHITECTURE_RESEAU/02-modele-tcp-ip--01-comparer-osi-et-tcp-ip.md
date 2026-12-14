**Niveau de difficulté : Junior**

# Comparer les modèles OSI et TCP/IP dans Packet Tracer

![Topologie Packet Tracer avec PC0, Switch0 et Server0](../../image/P-01/02/1.png)

## Scénario

Un poste (`PC0` / `PC-A`) envoie un `ping`, puis ouvre une page Web hébergée
sur `Server0` (`Server-PT`). Les deux équipements sont dans le même réseau
local et le même VLAN. En mode **Simulation**, observe les PDU échangés et
associe les protocoles visibles aux couches des modèles OSI et TCP/IP.

## Objectifs

- Associer Ethernet, IP, ICMP, TCP et HTTP aux fonctions des modèles OSI et
  TCP/IP.
- Distinguer une couche du modèle d’un protocole réellement visible dans
  Packet Tracer.
- Expliquer pourquoi les couches OSI et TCP/IP ne se découpent pas exactement
  de la même façon.

## Rappel minimal

| Modèle TCP/IP | Correspondance OSI usuelle |
|---|---|
| Application | Application, présentation et session |
| Transport | Transport |
| Internet | Réseau |
| Accès réseau | Liaison et physique |

Cette correspondance est un modèle pédagogique. Elle ne signifie pas qu’un
protocole occupe toujours une seule couche OSI ni qu’un échange simple active
toutes les couches.

## Matériel, topologie et adressage

- **Matériel :** Packet Tracer, un switch `2960-24TT`, un PC `PC-PT` et un
  serveur `Server-PT`.
- **Topologie :** `PC0` relié à `Switch0` sur `Fa0/1`, puis `Switch0` relié à
  `Server0` sur `Fa0/2`. Les deux équipements sont dans le même VLAN.
- **Adressage :**

  | Équipement | Adresse IPv4 | Masque |
  |---|---|---|
  | `PC0` (`PC-A`) | `192.0.2.10` | `255.255.255.0` |
  | `Server0` (`Server-PT`) | `192.0.2.20` | `255.255.255.0` |

> *Observation relevée :* les deux équipements sont reliés au switch
> `2960-24TT` dans le même VLAN et utilisent les adresses du plan ci-dessus.

## Étapes de réalisation

### Étape 1 — Construire la topologie et configurer les adresses

1. Place `PC0` (`PC-PT`), `Switch0` (`2960-24TT`) et `Server0` (`Server-PT`).
2. Relie `PC0` à `Fa0/1` du switch et `Server0` à `Fa0/2`.
3. Dans **Desktop > IP Configuration**, configure :
   - `PC0` : IP `192.0.2.10`, masque `255.255.255.0`;
   - `Server0` : IP `192.0.2.20`, masque `255.255.255.0`.

### Étape 2 — Activer le service HTTP

1. Ouvre `Server0`, puis **Services > HTTP**.
2. Vérifie que le service **HTTP** est activé (**On**).
3. Depuis `PC0`, l’accès au serveur se fera par son adresse IP :
   `http://192.0.2.20`.

### Étape 3 — Vérifier le ping et l’accès Web

1. Sur `PC0`, ouvre **Desktop > Command Prompt** et lance :

   ```text
   ping 192.0.2.20
   ```

   Résultat de référence : 4 paquets envoyés, 4 reçus, `0% loss`, avec
   `TTL=128`.
2. Sur `PC0`, ouvre **Desktop > Web Browser** et charge
   `http://192.0.2.20`. La page d’accueil Cisco Packet Tracer doit s’afficher.

![Résultat du ping et page Web ouverte depuis PC0](../../image/P-01/02/2.png)

> *Observation relevée :* ping réussi sans perte (`TTL=128`) et page Web
> chargée depuis `http://192.0.2.20`.

### Étape 4 — Observer les PDU en mode Simulation

1. Passe en mode **Simulation**.
2. Dans **Edit Filters**, garde **ARP**, **ICMP**, **TCP** et **HTTP** visibles.
3. Relance `ping 192.0.2.20`, puis charge de nouveau
   `http://192.0.2.20` dans **Web Browser**.
4. Fais avancer la simulation et ouvre les PDU associés. Consulte les onglets
   **OSI Model** et **Outbound PDU Details**.

Sur le PDU sortant **ICMP Echo Request** de `PC0` vers `Server0`, une capture
de référence montre notamment :

- **Ethernet II :** `SRC ADDR: 0090.2101.EC66`,
  `DEST ADDR: 0030.A334.BBD6`, `TYPE: 0x0800`.
- **IP :** `VER: 4`, `IHL: 5`, `TL: 28`, `TTL: 255`, `PRO: 0x01` (ICMP),
  `SRC IP: 192.0.2.10`, `DST IP: 192.0.2.20`.
- **ICMP :** `TYPE: 0x08` (Echo Request), `CODE: 0x00`, `ID: 0x0006`,
  `SEQ NUMBER: 8`, suivi de `DATA (VARIABLE LENGTH)`. Il n’y a pas d’en-tête
  TCP/UDP ni de numéro de port.
- **Vue OSI Model :** `Layer 1: Port(s): FastEthernet0` et les couches
  d’encapsulation associées illustrent le traitement représenté par
  Packet Tracer.

Les adresses MAC, l’identifiant ICMP, le numéro de séquence et certaines
valeurs affichées peuvent varier selon la simulation. Compare tes observations
avec ta propre capture.

![Détails des PDU dans le mode Simulation de Packet Tracer](../../image/P-01/02/3.png)

> *Observation relevée :* les champs d’en-tête (MAC, IP, type ICMP, protocole
> IP, ports TCP ou informations HTTP) dépendent du PDU sélectionné. La vue
> **OSI Model** représente le traitement de façon pédagogique.

## Grille de correspondance OSI / TCP/IP

| Fonction | Protocole observé | Couche TCP/IP | Couche(s) OSI | Champs observables et remarques |
|---|---|---|---|---|
| Application Web | HTTP | Application | Application | Requête `GET` et réponse Web (`200 OK` / page HTML); le port `80` relève de TCP. |
| Transport Web | TCP | Transport | Transport | Port source éphémère, port destination `80`, drapeaux (`SYN`, `ACK`, etc.) et numéros de séquence. |
| Test de connectivité | ICMP | Internet | Réseau | `TYPE: 0x08` (Echo Request), type `0` (Echo Reply) et `PRO: 0x01` dans IP; aucun port TCP/UDP. |
| Livraison locale | Ethernet / ARP | Accès réseau | Liaison / physique | Adresses MAC source/destination; ARP utilise une diffusion Ethernet (`FFFF.FFFF.FFFF`). |

## Distinguer les couches et les protocoles

- **Couche du modèle et protocole visible :** une couche est un niveau
  fonctionnel abstrait (par exemple *Session*, *Présentation* ou *Accès
  réseau*). Un protocole (`ARP`, `ICMP`, `TCP`, `HTTP`) définit des règles
  d’échange concrètes et possède des champs observables (MAC, IP, ports, types
  et codes). Dans Packet Tracer, la vue **OSI Model** est une représentation
  pédagogique : elle ne montre ni les signaux électriques ou optiques ni
  toutes les subtilités d’une capture physique.
- **Différence de découpage :** OSI sépare *Liaison* et *Physique*, ainsi que
  *Session* et *Présentation*, en sept couches. TCP/IP regroupe *Liaison* et
  *Physique* dans **Accès réseau**, et regroupe *Application*,
  *Présentation* et *Session* dans **Application**, en quatre couches.
- `ping` utilise ICMP directement au-dessus d’IP, sans couche transport
  TCP/UDP.

## Remise à zéro

Réinitialise la simulation (**Reset Simulation**) et repasse en mode
**Realtime** si nécessaire. Vérifie les adresses `192.0.2.10/24` et
`192.0.2.20/24`, désactive les services inutilisés et arrête la maquette.
Ne connecte pas ce laboratoire à un réseau réel.

## **[The End]**
