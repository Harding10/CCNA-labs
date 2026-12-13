**Niveau de difficulté : Intermédiaire**

# Observer l’isolation et le chemin réseau d’un hôte virtualisé

## Scénario

Dans une maquette isolée, comparez un segment sans passerelle à un segment
relié par un routeur. Cette expérience illustre l’isolation et le chemin vers
un autre réseau; elle ne simule pas les fonctions d’un hyperviseur.

## Rappel minimal

- **Réseau isolé / host-only :** connectivité limitée au segment défini par
  l’hyperviseur.
- **NAT :** l’hyperviseur traduit généralement les adresses des invités.
- **Ponté :** l’invité est raccordé au LAN comme un hôte distinct.

Les noms et le comportement dépendent de l’hyperviseur. Ne changez aucun
adaptateur de votre poste ni d’un réseau réel pour ce TP.

## Matériel, topologie et adressage

Packet Tracer ou GNS3, deux VPCS, un switch Cisco simulé et un routeur Cisco
simulé. Utilisez deux segments de documentation :

Dans Packet Tracer, configurez les PC par **Desktop > IP Configuration**;
les commandes `ip` et `show ip` ci-dessous sont celles de VPCS dans GNS3.

| Équipement | Interface / port | Adresse |
|---|---|---|
| PC-A | S1 Fa0/1 | `192.0.2.10/24` |
| R1 | G0/0, segment A | `192.0.2.1/24` |
| R1 | G0/1, segment B | `198.51.100.1/24` |
| PC-B | S2 Fa0/1 | `198.51.100.10/24` |

Reliez PC-A à S1 et S1 à R1 G0/0; reliez R1 G0/1 à S2 puis PC-B. Les
préfixes sont réservés aux exemples et ne doivent pas être annoncés sur
Internet.

## Étapes

1. Créez la topologie dans Packet Tracer ou GNS3. Pour chaque VPCS, configurez
   l’adresse et la passerelle :
   ```text
   PC-A> ip 192.0.2.10/24 192.0.2.1
   PC-B> ip 198.51.100.10/24 198.51.100.1
   PC-A> show ip
   PC-B> show ip
   ```
2. Sur R1, configurez les deux interfaces (adaptez leur nom à l’image) :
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
3. Vérifiez d’abord l’isolation : déconnectez uniquement le lien virtuel
   S1–R1, puis lancez `PC-A> ping 198.51.100.10`. Notez l’échec; ne
   déconnectez rien d’autre.
4. Reconnectez le lien virtuel. Relancez le ping, puis observez la décision
   de routage avec `R1# show ip route 198.51.100.10` et les voisins avec
   `R1# show ip arp`.
5. Expliquez en quoi les segments de la maquette représentent une isolation
   ou un raccordement routé, et pourquoi ils ne reproduisent ni NAT
   d’hyperviseur ni pontage vers un LAN physique.

## Résultat à vérifier et livrable

Le ping échoue quand le lien virtuel vers R1 est retiré et réussit après son
rétablissement. R1 affiche deux réseaux directement connectés. Remettez le
schéma, les sorties `show ip interface brief` et `show ip route`, les deux
résultats du ping et un tableau « mode étudié / preuve observée / limite ».

## Dépannage et remise à zéro

Vérifiez les câbles virtuels, l’état `up/up`, les préfixes des VPCS et les
passerelles. Si le ping ne revient pas, comparez `show ip route` et
`show ip arp`; restaurez le lien S1–R1 et les adresses du tableau. Arrêtez la
maquette après la collecte. GNS3 et Packet Tracer n’émulent pas les modes
host-only, NAT ou ponté d’un hyperviseur.
