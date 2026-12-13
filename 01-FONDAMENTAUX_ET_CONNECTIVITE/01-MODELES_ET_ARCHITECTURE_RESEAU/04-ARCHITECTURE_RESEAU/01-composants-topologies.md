**Niveau de difficulté : Junior**

# Lab 01 — Monter et dépanner une petite topologie

## Parcours

- **Difficulté principale :** Débutant
- **Durée principale :** 45 min
- **Extension pratique :** Débutant + — 20 min
- **Prérequis :** aucun ; savoir relier des équipements dans Packet Tracer.

## Ce que vous allez apprendre

- Distinguer le rôle d'un PC, d'un commutateur de couche 2 et d'un routeur dans une petite topologie.
- Comprendre comment un commutateur relie les hôtes d'un même LAN et comment un routeur permet de joindre un autre sous-réseau.
- Vérifier une connectivité avec `ping` et l'état des interfaces, puis relier les résultats à une panne de lien ou d'équipement.
- Observer les trames ARP/ICMP et les effets d'une panne sur les autres hôtes.
- En extension, observer comment STP évite une boucle lorsque des commutateurs sont reliés par plusieurs chemins.

Les VLAN ne sont pas configurés dans ce premier lab ; ils sont abordés dans le [TP VLAN et trunk 802.1Q](../../../02-COMMUTATION_ET_ACCES_RESEAU/03-TRUNK_802_1Q/02-CONFIGURATION_TRUNK/01-vlan-trunks.md).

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

## Atelier pratique GNS3 — Lab 01 — Monter et dépanner une petite topologie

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
