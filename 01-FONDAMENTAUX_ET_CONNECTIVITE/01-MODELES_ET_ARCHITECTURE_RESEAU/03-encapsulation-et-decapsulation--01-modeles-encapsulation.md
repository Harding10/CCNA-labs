**Niveau de difficulté : Junior**

# Lab 02 — Observer l'encapsulation et le prochain saut

## Parcours

- **Difficulté principale :** Débutant
- **Durée principale :** 55 min
- **Extension pratique :** Débutant + — 25 min
- **Prérequis :** Lab 01 ; adresses IP et ping.

## Mission

Comparez un ping dans le même LAN et un ping routé. Capturez le trafic et relevez les adresses réellement présentes à chaque étape : la découverte de voisin, la trame Ethernet et le paquet IP.

## Topologie

Dans Packet Tracer, utilisez 2 PC, un switch et un routeur à deux interfaces. PC-A `192.0.2.10/24`, passerelle `192.0.2.1`; PC-B `192.0.2.20/24`; PC-C `198.51.100.20/24`, passerelle `198.51.100.1`. R1 G0/0=`192.0.2.1/24`, G0/1=`198.51.100.1/24`. Les préfixes sont des adresses de documentation.

```text
PC-A ─┐
      ├─ SW1 ── R1 G0/0 / G0/1 ── PC-C
PC-B ─┘
```

Configurez R1 :

```text
enable
configure terminal
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
interface GigabitEthernet0/1
 ip address 198.51.100.1 255.255.255.0
 no shutdown
end
show ip interface brief
show ip route
```

## Manipulations

1. Dans **Simulation**, filtrez ARP et ICMP. Videz les événements / redémarrez la simulation, puis faites `ping 192.0.2.20` depuis PC-A. Notez l'éventuel ARP préalable et les adresses IP/MAC de la requête/réponse.
2. Faites `ping 198.51.100.20`. Ouvrez les détails du paquet sur PC-A, R1 et PC-C. Inscrivez les IP source/destination et MAC source/destination sur chaque segment.
3. Dans une capture Wireshark locale, remplacez l'étape précédente par `ping -c 2 127.0.0.1`, puis pinguez une adresse de votre propre interface (voir `ip addr`). Filtrez `icmp or arp`; identifiez les limites de ce que la capture loopback montre.
4. Complétez la grille « événement observé / couche ou fonction / preuve dans capture ». N'inscrivez « non observé » que si l'outil ne montre pas le champ.

# Terminal 1 : capture sur loopback
sudo tcpdump -ni lo -vv 'icmp or tcp or udp'
# Terminal 2
ping -c 2 127.0.0.1
```

La capture loopback sert à manipuler les paquets IP mais ne montre pas une trame Ethernet routée. Pour une observation Ethernet, capturez sur votre propre interface avec `sudo tcpdump -ni <interface> -e 'arp or icmp'` pendant un ping vers la passerelle; remplacez `<interface>` par le nom donné par `ip link`. N'effectuez cette capture que sur votre hôte et son réseau autorisé. Affichez les voisins avec `ip neigh`.

## Correction reproductible

| Échange | IP source/destination | MAC destination sur le lien local |
|---|---|---|
| PC-A vers PC-B | `192.0.2.10` → `192.0.2.20` | MAC de PC-B |
| PC-A vers PC-C, segment A | `192.0.2.10` → `198.51.100.20` | MAC de R1 G0/0, après ARP si nécessaire |
| PC-A vers PC-C, segment B | mêmes IP de bout en bout | MAC source de R1 G0/1 et MAC du PC-C |

PC-A compare sa propre adresse et le préfixe `/24` à la destination. PC-B est local ; PC-C ne l'est pas, donc PC-A envoie à sa passerelle. R1 retire la trame entrante et en émet une nouvelle sur l'autre interface. En routage simple, les IP source/destination restent les mêmes ; les adresses MAC changent à chaque lien. Le paquet peut aussi montrer un TTL décrémenté.

ARP associe une IPv4 locale à une MAC. Il ne résout pas un nom DNS. ICMP Echo Request/Reply est le trafic du ping. Les couches transport (TCP/UDP, ports) ne sont pas présentes dans ce ping ICMP. Les couches OSI/TCP-IP sont donc illustrées par des champs capturés et non par un tableau à apprendre par cœur.

## Extension pratique — TCP et UDP

Sur un hôte Linux avec Python 3, démarrez un serveur HTTP local dans un terminal : `python3 -m http.server 8000 --bind 127.0.0.1`. Dans un deuxième terminal, capturez `sudo tcpdump -ni lo -vv 'tcp port 8000'`; dans un troisième, lancez `curl http://127.0.0.1:8000/`. Repérez SYN, SYN-ACK, ACK, puis arrêtez les deux premiers processus avec Ctrl+C. La connexion utilise TCP; il n'y a pas de routeur physique dans cette expérience. Dans Packet Tracer, cette extension peut être faite en mode Simulation avec un service HTTP activé.

## Résultats attendus et remise

Le ping local montre la résolution de voisin si le cache est vide; le ping routé vise le MAC de la passerelle sur le premier segment. Remettez la grille, deux captures annotées ou sorties et la topologie. La simulation peut simplifier les champs : notez ce qui a été réellement vu.

## Atelier pratique GNS3 — Lab 02 — Observer l'encapsulation et le prochain saut

**Scénario :** Deux postes du même VLAN échangent un ping; relevez la preuve concrète liée à l’encapsulation/couche décrite par cette leçon.

### Topologie et mise en place

1. Dans GNS3, ajoutez `PC-A (VPCS) — SW1 (IOSvL2) — PC-B (VPCS)`, câblez les VPCS sur `Gi0/0` et `Gi0/1` et vérifiez les noms réels avec `show interfaces status`.
2. Dans VPCS, saisissez `ip 192.0.2.10/24` et `ip 192.0.2.20/24`; lancez une capture GNS3 sur le lien seulement si vous devez analyser les champs d’une trame.

### Configuration IOS / VPCS

```ios
SW1# configure terminal
SW1(config)# interface range gi0/0 - 1
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 1
SW1(config-if-range)# no shutdown
SW1(config)# end
SW1# show mac address-table dynamic
```

PC-A `ping 192.0.2.20` reçoit des réponses; `show mac address-table dynamic` apprend les deux MAC sur les ports attendus. Une capture de lien GNS3 montre Ethernet/IP/ICMP selon les détails réellement disponibles.

### Dépannage et remise à zéro

Si le ping échoue, vérifiez `show interfaces status`, même VLAN, masque et table MAC. Fermez la capture, remettez les ports en VLAN initial et arrêtez la maquette; le switch virtuel ne simule pas les caractéristiques physiques du média.
