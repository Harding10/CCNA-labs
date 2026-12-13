**Niveau de difficulté : Junior**

# Lire la table ARP d’un routeur Cisco

## Scénario

Un technicien veut distinguer les voisins locaux du prochain saut. Générez
un ping dans le LAN puis un ping vers un deuxième LAN et observez la table
ARP du routeur dans une maquette isolée.

## Rappel minimal

ARP associe une IPv4 locale à une MAC. Un routeur conserve une table de
voisins par interface; pour une destination distante, le poste utilise la
MAC de sa passerelle et le routeur résout celle du prochain hôte.

## Matériel, topologie et adressage

Packet Tracer ou GNS3 : `PC-A — SW1 — R1 — SW2 — PC-B`. PC-A
`192.0.2.10/24`, passerelle `.1`; R1 G0/0 `.1/24`; R1 G0/1
`198.51.100.1/24`; PC-B `198.51.100.10/24`, passerelle `.1`.
Préfixes de documentation, sans connexion externe.

Dans Packet Tracer, configurez les PC via **Desktop > IP Configuration**;
les commandes `ip` sont celles des VPCS sous GNS3.

## Étapes

1. Configurez les VPCS :
   ```text
   PC-A> ip 192.0.2.10/24 192.0.2.1
   PC-B> ip 198.51.100.10/24 198.51.100.1
   ```
   Puis configurez les deux interfaces de R1 :
   ```ios
   R1(config)# interface g0/0
   R1(config-if)# ip address 192.0.2.1 255.255.255.0
   R1(config-if)# no shutdown
   R1(config)# interface g0/1
   R1(config-if)# ip address 198.51.100.1 255.255.255.0
   R1(config-if)# no shutdown
   R1# show ip interface brief
   R1# show ip arp
   ```
2. Depuis PC-A, pinguez la passerelle `192.0.2.1`, puis relevez
   `R1# show ip arp`. Associez l’entrée à G0/0.
3. Depuis PC-A, pinguez PC-B `198.51.100.10`. Affichez de nouveau la table
   ARP sur R1; identifiez l’entrée du PC-B sur G0/1.
4. Dans Packet Tracer Simulation ou une capture GNS3 limitée au lien de la
   maquette, relevez une requête et réponse ARP. Ne capturez aucun réseau
   réel.
5. Si la table ne change pas, utilisez uniquement dans Packet Tracer
   **Reset Simulation**; dans GNS3, redémarrez les nœuds VPCS de test, puis
   relancez les pings.

## Résultat attendu et livrable

Après le ping, `show ip arp` affiche les voisins sur les interfaces
correspondantes. Une table vide avant génération de trafic est normale.
Remettez les sorties avant/après, les deux pings et une annotation indiquant
quelle MAC est résolue sur chaque LAN.

## Dépannage et remise à zéro

Vérifiez les interfaces `up/up`, les IP/mask, les passerelles et
`show ip route`. Si la capture reste vide, vérifiez que le bon lien virtuel
est sélectionné. Réinitialisez la simulation et arrêtez la maquette; ne
videz jamais de table ARP sur un équipement réel.
