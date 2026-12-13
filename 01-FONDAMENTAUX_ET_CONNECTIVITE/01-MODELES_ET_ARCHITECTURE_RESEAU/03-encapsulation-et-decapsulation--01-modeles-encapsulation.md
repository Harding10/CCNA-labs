**Niveau de difficulté : Junior**

# Observer l’encapsulation et le prochain saut

## Scénario

Comparez un ping dans le même LAN et un ping routé, puis observez une requête
HTTP vers un serveur distant. Relevez les adresses réellement visibles à
chaque étape dans une maquette Packet Tracer.

## Objectifs

- Distinguer trame Ethernet, paquet IP et données de transport/application.
- Montrer que les adresses MAC changent à chaque lien routé alors que les
  adresses IP de bout en bout restent les mêmes dans cette maquette.
- Associer ARP, ICMP, TCP et HTTP aux échanges observés.

## Rappel minimal

L’encapsulation ajoute les informations nécessaires à chaque couche. ARP
résout un voisin IPv4 local; ICMP porte le ping; TCP et HTTP interviennent
dans la requête Web. Un routeur retire la trame entrante et en construit
une nouvelle pour le lien de sortie.

## Matériel, topologie et adressage

Packet Tracer, deux switchs, un routeur à deux interfaces, PC-A, PC-B et
Server-PT. PC-A `192.0.2.10/24`, PC-B `192.0.2.20/24`, R1 G0/0
`192.0.2.1/24`; Server-PT `198.51.100.20/24`, passerelle
`198.51.100.1`; R1 G0/1 `198.51.100.1/24`. Les préfixes sont réservés à
la documentation; ne connectez pas la maquette à un réseau réel.

```text
PC-A ─┐
      ├─ SW1 ─ R1 G0/0 / G0/1 ─ SW2 ─ Server-PT
PC-B ─┘
```

## Étapes

1. Construisez le schéma et configurez les adresses des hôtes via
   **Desktop > IP Configuration**. Configurez R1 :
   ```ios
   R1(config)# interface g0/0
   R1(config-if)# ip address 192.0.2.1 255.255.255.0
   R1(config-if)# no shutdown
   R1(config)# interface g0/1
   R1(config-if)# ip address 198.51.100.1 255.255.255.0
   R1(config-if)# no shutdown
   R1# show ip interface brief
   R1# show ip route
   ```
2. Sur Server-PT, ouvrez **Services > HTTP** et activez HTTP. Dans PC-A,
   lancez `ping 192.0.2.20`, puis `ping 198.51.100.20`; enfin ouvrez le
   navigateur vers `http://198.51.100.20`.
3. Passez en **Simulation**, filtrez ARP, ICMP, TCP et HTTP. Réinitialisez
   la liste des événements, puis relancez chaque test séparément.
4. Ouvrez les détails du PDU sur PC-A, R1 et Server-PT. Relevez les IP
   source/destination et les MAC source/destination sur chaque segment.
5. Complétez la grille avec les champs réellement visibles :

   | Échange | IP source/destination | MAC destination sur le lien |
   |---|---|---|
   | PC-A vers PC-B, LAN local | `192.0.2.10` → `192.0.2.20` | MAC de PC-B |
   | PC-A vers Server, segment A | `192.0.2.10` → `198.51.100.20` | MAC de R1 G0/0 |
   | R1 vers Server, segment B | `192.0.2.10` → `198.51.100.20` | MAC de Server-PT |
   | Requête Web | HTTP dans TCP/IP | mêmes règles de lien local |

6. Expliquez pourquoi le paquet destiné au serveur utilise la MAC de la
   passerelle sur le premier segment et celle du serveur sur le second.

## Résultat attendu et livrable

Les pings réussissent dans le même LAN et à travers R1; le serveur affiche
sa page Web. La simulation montre ARP avant l’envoi si aucun voisin n’est
en cache. Remettez la grille, la table `show ip route` et des captures ou
vues PDU annotées. La simulation peut simplifier certains champs : signalez
ce qui n’est pas montré au lieu de le déduire.

## Dépannage et remise à zéro

Vérifiez les adresses, masques, passerelles, état des interfaces et service
HTTP. Contrôlez `show ip interface brief`, `show ip route` et les paramètres
du serveur. Réinitialisez Simulation, restaurez les adresses du tableau,
désactivez HTTP et arrêtez le projet. N’utilisez pas de capture sur une
interface réelle.
