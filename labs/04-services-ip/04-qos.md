# Lab 04 — QoS

## Mission

- **Difficulté :** avancé · **Durée :** 60–90 min
- **Scénario :** un transfert important dégrade un flux interactif sur la liaison WAN d'une agence.
- **Mission :** faire coexister un flux marqué EF et un transfert marqué AF21 sur un lien limité; mesurer latence, débit et compteurs avant/après politique.
- **Matériel :** GNS3 avec IOS MQC fonctionnel et deux clients `iperf3`, ou variante Linux `tc` ci-dessous. Packet Tracer peut accepter certaines commandes sans simuler réellement les files; dans ce cas, exécuter la variante Linux pour obtenir des mesures.

## Topologie

`Client A / Client B — LAN 10.44.1.0/24 — routeur — 10.44.2.0/24 — serveur iperf3`

| Équipement | Adresse |
|---|---|
| Routeur, côté clients | `10.44.1.1/24` |
| Client A / Client B | `10.44.1.10/24`, `.11/24`, passerelle `.1` |
| Routeur, côté serveur | `10.44.2.1/24` |
| Serveur iperf3 | `10.44.2.10/24`, passerelle `.1` |

Lancer les connexions uniquement entre ces nœuds. Pour produire une congestion reproductible, le goulot doit être plus lent que le débit agrégé des clients.

## Manipulations

1. Démarrez un serveur `iperf3`; vérifiez le chemin IP et faites une mesure TCP sans QoS pendant 30 secondes.
2. Créez deux flux UDP simultanés : interactif DSCP EF (faible débit) et bulk DSCP AF21 (débit supérieur à la capacité du lien).
3. Appliquez la politique de sortie à l'interface du goulot. Répétez les flux simultanés et comparez la latence/perte et les compteurs.
4. Retirez la politique et répétez une dernière mesure. Comparez les résultats directement dans la console.

## Variante routeur Cisco IOS MQC

Cette politique classe des paquets déjà marqués. Adapter l'interface au port de sortie réellement congestionné :

```text
enable
configure terminal
class-map match-any LAB-INTERACTIVE
 match dscp ef
exit
class-map match-any LAB-BULK
 match dscp af21
exit
policy-map LAB-WAN-OUT
 class LAB-INTERACTIVE
  priority percent 10
 class LAB-BULK
  bandwidth percent 30
 class class-default
  fair-queue
exit
interface GigabitEthernet0/1
 service-policy output LAB-WAN-OUT
end
```

Sur des plateformes IOS qui refusent `fair-queue`, supprimer seulement cette ligne. `priority percent` et `bandwidth percent` varient selon le modèle, la version et la bande passante de référence de l'interface. Si l'image ne propose pas de compteurs/ordonnanceur QoS ou refuse la politique, ne pas conclure à partir de la seule configuration : utiliser la variante Linux.

Depuis les clients, lancer en même temps les flux suivants, en remplaçant l'adresse :

```sh
# Client interactif : DSCP EF, faible débit
iperf3 -c 10.44.2.10 -u -b 200K -t 45 -S 0xb8

# Client de transfert : DSCP AF21, charge supérieure au débit du goulot
iperf3 -c 10.44.2.10 -u -b 8M -t 45 -S 0x48
```

`0xb8` est le champ DS complet correspondant au DSCP EF; `0x48` correspond à AF21. Confirmer les compteurs/classes sur le routeur :

```text
show policy-map interface GigabitEthernet0/1
show interfaces GigabitEthernet0/1
show running-config | section policy-map
```

Les paquets doivent compter dans la classe correspondante pendant les flux. La politique agit uniquement sur les paquets sortants de l'interface indiquée.

## Variante Linux locale reproductible avec `tc`

Utiliser un hôte Linux de routeur dans GNS3 avec `eth0` vers les clients et `eth1` vers le serveur. Configurer les interfaces et le routage IP sur le routeur :

```sh
sudo apt-get update
sudo apt-get install -y iproute2 iperf3
sudo ip link set eth0 up
sudo ip addr add 10.44.1.1/24 dev eth0
sudo ip link set eth1 up
sudo ip addr add 10.44.2.1/24 dev eth1
sudo sysctl -w net.ipv4.ip_forward=1
```

Configurer les deux clients en `.10/24` et `.11/24` avec passerelle `10.44.1.1`, et le serveur en `10.44.2.10/24` avec passerelle `10.44.2.1`. Installer `iperf3` sur les clients et le serveur si nécessaire. Sur le serveur :

```sh
iperf3 -s
```

Sur des nœuds Linux, appliquer ces adresses (adapter `eth0` au nom de l'interface) :

```sh
# Client A
sudo ip addr add 10.44.1.10/24 dev eth0
sudo ip route replace default via 10.44.1.1
# Client B : utiliser 10.44.1.11/24 à la place de .10
# Serveur
sudo ip addr add 10.44.2.10/24 dev eth0
sudo ip route replace default via 10.44.2.1
```

Pour la mesure de référence, limiter d'abord la sortie à 5 Mbit/s sans classes prioritaires et lancer les deux flux concurrents :

```sh
sudo tc qdisc replace dev eth1 root tbf rate 5mbit burst 32kbit latency 400ms
```

Ensuite, remplacer le limiteur par une discipline HTB sur le seul port de sortie vers le serveur. Elle conserve le même plafond de 5 Mbit/s, réserve 1 Mbit/s minimum à EF et 3 Mbit/s minimum à AF21; le trafic non classé utilise la classe par défaut.

```sh
sudo tc qdisc replace dev eth1 root handle 1: htb default 30
sudo tc class replace dev eth1 parent 1: classid 1:1 htb rate 5mbit ceil 5mbit
sudo tc class replace dev eth1 parent 1:1 classid 1:10 htb rate 1mbit ceil 5mbit prio 0
sudo tc class replace dev eth1 parent 1:1 classid 1:20 htb rate 3mbit ceil 5mbit prio 1
sudo tc class replace dev eth1 parent 1:1 classid 1:30 htb rate 1mbit ceil 5mbit prio 2
sudo tc qdisc replace dev eth1 parent 1:10 handle 10: fq_codel
sudo tc qdisc replace dev eth1 parent 1:20 handle 20: fq_codel
sudo tc qdisc replace dev eth1 parent 1:30 handle 30: fq_codel
sudo tc filter replace dev eth1 protocol ip parent 1: prio 1 u32 match ip tos 0xb8 0xfc flowid 1:10
sudo tc filter replace dev eth1 protocol ip parent 1: prio 2 u32 match ip tos 0x48 0xfc flowid 1:20
```

Les marques DSCP du générateur correspondent aux filtres `tc`. Lancer les deux commandes iperf3 simultanément depuis les clients comme ci-dessus. Afficher les compteurs :

```sh
sudo tc -s qdisc show dev eth1
sudo tc -s class show dev eth1
sudo tc -s filter show dev eth1 parent 1:
```

Nettoyer la politique Linux à la fin :

```sh
sudo tc qdisc del dev eth1 root
```

## Tests et critères de réussite

Noter le RTT/ping avant, sous charge sans politique, puis sous charge avec politique. Examiner les pertes UDP annoncées par `iperf3` et les compteurs classes.

**Réussite si :** une mesure de base a été faite; sous trafic concurrent le débit total est limité par la liaison de lab; EF et AF21 sont classés dans la bonne file (compteurs non nuls); le flux EF conserve un débit compatible avec sa charge de 200 Kbit/s et présente moins de pertes ou de variation de délai que le test sans politique; la suppression de la politique remet la configuration du lien à l'état initial. Si le test n'induit pas de congestion, augmenter progressivement le débit bulk (sans dépasser le réseau isolé) ou limiter davantage la sortie.

Si les deux compteurs QoS restent à zéro, vérifier l'interface/sens, les DSCP effectivement émis (`iperf3 -S`), puis le filtre. La capacité `bandwidth` IOS seule n'est pas une limitation de débit physique : pour la variante IOS, créer le goulot avec un lien réellement lent ou un équipement de lab limité.
