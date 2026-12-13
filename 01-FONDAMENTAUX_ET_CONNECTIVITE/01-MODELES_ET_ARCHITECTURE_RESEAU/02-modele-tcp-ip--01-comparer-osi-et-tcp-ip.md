**Niveau de difficulté : Junior**

# Comparer les modèles OSI et TCP/IP dans Packet Tracer

## Scénario

Vous devez expliquer les informations échangées lorsqu’un poste envoie un
ping puis ouvre une page Web sur un serveur du même LAN. Observez les PDU
dans une maquette Cisco et associez chaque protocole à ses couches.

## Objectifs

- Associer Ethernet, IP, ICMP, TCP et HTTP aux fonctions des deux modèles.
- Distinguer une couche du modèle d’un protocole réellement visible.
- Expliquer pourquoi les couches OSI et TCP/IP ne se découpent pas
  exactement de la même façon.

## Rappel minimal

| TCP/IP | Correspondance OSI usuelle |
|---|---|
| Application | Application, présentation, session |
| Transport | Transport |
| Internet | Réseau |
| Accès réseau | Liaison et physique |

Ce regroupement est un modèle pédagogique; il ne signifie pas que chaque
protocole occupe une seule couche OSI dans tous les cas.

## Matériel, topologie et adressage

Packet Tracer, un switch 2960, PC-A et Server-PT dans le même VLAN. PC-A :
`192.0.2.10/24`; serveur : `192.0.2.20/24`. Aucun routeur ni accès externe.
Les adresses sont réservées à la documentation.

## Étapes

1. Construisez `PC-A — SW1 — Server-PT` et configurez les deux IP dans
   Desktop > IP Configuration.
2. Sur Server-PT, ouvrez **Services > HTTP** et activez HTTP. Dans
   **Services > DNS**, si vous testez aussi la résolution de noms, ajoutez
   `web.lab` → `192.0.2.20`; sinon, utilisez directement l’adresse IP.
3. Dans PC-A, ouvrez **Desktop > Command Prompt**, lancez
   `ping 192.0.2.20`, puis ouvrez **Web Browser** vers
   `http://192.0.2.20`.
4. Passez en **Simulation**. Filtrez l’affichage sur ARP, ICMP, TCP et HTTP,
   puis relancez ping et HTTP. Ouvrez chaque PDU et relevez les informations
   affichées par Packet Tracer dans les vues OSI et Inbound/Outbound PDU.
5. Complétez cette grille avec les observations de la maquette :

   | Fonction | Protocole observé | Couche TCP/IP | Couche(s) OSI |
   |---|---|---|---|
   | Application Web | HTTP | Application | Application |
   | Transport Web | TCP | Transport | Transport |
   | Test de connectivité | ICMP | Internet | Réseau |
   | Livraison locale | Ethernet / ARP | Accès réseau | Liaison / physique |

6. Notez les champs réellement visibles (MAC, IP, ports si présents) et
   distinguez-les des fonctions théoriques que le simulateur ne montre pas.

## Résultat attendu et livrable

Le ping produit des PDU ICMP; l’accès à la page produit une séquence TCP puis
HTTP. Remettez le schéma, la grille remplie et une capture ou transcription
annotée d’un PDU. Une vue OSI de Packet Tracer est une représentation
pédagogique et non une capture physique.

## Dépannage et remise à zéro

Vérifiez les adresses et masques, l’état des interfaces, le service HTTP et
le filtre Simulation. Réinitialisez la simulation, restaurez les adresses
du tableau, désactivez les services inutilisés et arrêtez le projet. Ne
connectez pas la maquette à un réseau réel.
