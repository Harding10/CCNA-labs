# Lab 01 — Monter et dépanner une petite topologie

## Parcours

- **Difficulté principale :** Débutant
- **Durée principale :** 45 min
- **Extension pratique :** Débutant + — 20 min
- **Prérequis :** aucun ; savoir relier des équipements dans Packet Tracer.

## Mission

Montez deux petits LAN reliés par un routeur. Vérifiez le rôle effectif de chaque équipement en faisant communiquer les hôtes, puis en coupant deux liens différents. Il ne s'agit pas de réciter les rôles : relevez ce qui cesse réellement de fonctionner.

## Matériel et plan d'adressage

Packet Tracer est le parcours principal. Utilisez 4 PC, 2 commutateurs 2960 et un routeur à deux interfaces Ethernet. Choisissez les câbles automatiques (ou cuivre droit). Les préfixes sont réservés aux exemples.

```text
PC-A1 192.0.2.10/24 ─┐                 ┌─ 198.51.100.10/24 PC-B1
                     SW-A ─ R1 ─ SW-B
PC-A2 192.0.2.11/24 ─┘                 └─ 198.51.100.11/24 PC-B2
                    R1 G0/0 .1       G0/1 .1
```

Connectez A1/A2 à SW-A, B1/B2 à SW-B, puis SW-A à R1 G0/0 et SW-B à R1 G0/1. Les ports de switch n'ont pas besoin d'adresse IP. Passerelles : `192.0.2.1` pour A1/A2 et `198.51.100.1` pour B1/B2.

## Manipulations

1. Configurez les IP des PC dans **Desktop > IP Configuration**.
2. Sur R1, adaptez les noms de ports si nécessaire :

   ```text
   enable
   configure terminal
   interface GigabitEthernet0/0
    description LAN-A
    ip address 192.0.2.1 255.255.255.0
    no shutdown
   interface GigabitEthernet0/1
    description LAN-B
    ip address 198.51.100.1 255.255.255.0
    no shutdown
   end
   show ip interface brief
   ```

3. Depuis A1, pingez A2, puis B1. Utilisez **Simulation** pour voir les trames ARP/ICMP si disponible. Notez le port du switch traversé et les MAC source/destination avant et après le routeur.
4. Notez les états des interfaces et les résultats des deux pings. Débranchez le câble A1–SW-A, attendez quelques secondes et relevez les effets. Rebranchez-le et vérifiez le retour du ping.
5. Coupez ensuite le lien SW-A–R1. Testez à nouveau A1–A2 puis A1–B1. Restaurez le lien.
6. Dans un tableau, associez vos observations à ces éléments : hôte (PC), commutateur L2 (SW-A/B), routeur (R1), lien radio facultatif (AP). Indiquez quels postes restent joignables dans chaque panne. Sur R1, confirmez les ports avec `show ip interface brief`; sur SW-A, utilisez `show interfaces status`.

### Alternative locale sans Cisco : Linux avec `iproute2`

Ces commandes créent deux hôtes et un commutateur logiciel local. Elles ne modifient pas les interfaces réelles. Nécessite Linux, `iproute2` et `sudo`.

```bash
sudo ip netns add pc1
sudo ip netns add pc2
sudo ip link add br-lab type bridge
sudo ip link set br-lab up
sudo ip link add v1 type veth peer name sw1
sudo ip link add v2 type veth peer name sw2
sudo ip link set v1 netns pc1
sudo ip link set v2 netns pc2
sudo ip link set sw1 master br-lab
sudo ip link set sw2 master br-lab
sudo ip link set sw1 up
sudo ip link set sw2 up
sudo ip -n pc1 link set lo up
sudo ip -n pc1 link set v1 name eth0
sudo ip -n pc1 addr add 192.0.2.10/24 dev eth0
sudo ip -n pc1 link set eth0 up
sudo ip -n pc2 link set lo up
sudo ip -n pc2 link set v2 name eth0
sudo ip -n pc2 addr add 192.0.2.11/24 dev eth0
sudo ip -n pc2 link set eth0 up
sudo ip netns exec pc1 ping -c 3 192.0.2.11
sudo ip netns exec pc1 ip neigh
sudo ip link set sw1 down
sudo ip netns exec pc1 ping -c 2 192.0.2.11
sudo ip link set sw1 up
sudo ip netns exec pc1 ping -c 2 192.0.2.11
```

Attendu : le ping fonctionne, échoue quand `sw1` est arrêté, puis fonctionne après sa remise en service. Nettoyage :

```bash
sudo ip netns del pc1
sudo ip netns del pc2
sudo ip link del br-lab
```

## Correction par observation

| Test | Résultat attendu | Ce que le résultat permet de vérifier |
|---|---|---|
| A1 vers A2, même LAN | Réussite sans passer par R1 | SW-A commute les trames dans le LAN |
| A1 vers B1 | Réussite via R1 | Le routeur relie deux sous-réseaux |
| Câble de A1 coupé | A1 isolé ; A2 et LAN-B restent actifs | Une panne d'accès ne coupe pas tous les ports du switch |
| SW-A–R1 coupé | A1–A2 réussit ; A1–B1 échoue | Le routage vers l'autre LAN dépend de R1 et de ce lien |

Une liaison redondante ne se crée pas en ajoutant simplement un deuxième câble entre commutateurs : une boucle L2 peut perturber le réseau. **Extension pratique :** ajoutez SW-C, reliez SW-C à SW-A par deux câbles Ethernet (par exemple Fa0/23↔Fa0/23 et Fa0/24↔Fa0/24), puis lancez `show spanning-tree vlan 1` sur les deux commutateurs. Notez le port en forwarding et celui bloqué par STP. Ajoutez PC-C sur SW-C avec `192.0.2.12/24`, sans passerelle nécessaire pour ce test, et pingez-le depuis PC-A. Débranchez le lien forwarding, observez la convergence, puis rebranchez-le; le ping doit reprendre via le chemin restant. Ne faites pas cette extension sur un réseau de production; le délai et l'affichage dépendent du simulateur.

## À rendre

Schéma avec ports, tableau panne/impact, sorties de commandes ou captures avant/après et une phrase fondée sur chaque résultat observé.
