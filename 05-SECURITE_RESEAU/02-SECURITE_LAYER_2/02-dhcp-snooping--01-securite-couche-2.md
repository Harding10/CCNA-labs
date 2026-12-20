**Niveau de difficulté : Avancé**

# Lab — Bloquer un serveur DHCP non autorisé avec DHCP Snooping

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>

## Scénario

Une petite entreprise répartit ses postes sur deux switches d’accès. R1 fournit
les baux autorisés pour les VLAN 10 et 20. Un deuxième routeur, raccordé à un
port utilisateur de SW-B, a été configuré comme serveur DHCP de test par erreur.
Avant protection, ses offres peuvent atteindre les clients. Le travail consiste
à identifier les offres, définir les ports de confiance, puis prouver que
DHCP Snooping ne laisse passer que les réponses provenant de l’infrastructure
autorisée.

> **Périmètre obligatoire :** créer ce scénario exclusivement dans un projet
> GNS3 isolé, sans nœud Cloud, NAT, bridge ou connexion vers un réseau réel.
> Utiliser seulement les clients et équipements de la maquette. Ne pas générer
> de rafales de requêtes DHCP : un seul client de test suffit.

## Objectif unique

Configurer et valider **DHCP Snooping** sur les switches. Les VLAN, trunks,
interfaces et pools DHCP ne sont que le socle nécessaire au scénario. Ce lab
ne configure ni DAI, ni Port Security, ni BPDU Guard.

## Prérequis et matériel

- GNS3 avec trois switches IOSvL2, deux routeurs IOSv (ou images Cisco
  équivalentes qui prennent en charge les commandes utilisées).
- Quatre VPCS, tous dans le projet isolé.
- Savoir créer un VLAN, un trunk 802.1Q et un pool DHCP IOS.
- Vérifier avec `?` que l’image IOSvL2 prend en charge DHCP Snooping. Si elle
  ne le prend pas en charge, ne pas simuler le résultat : utiliser une image
  compatible ou Packet Tracer si la version implémente cette fonction.

Les images Cisco doivent être obtenues et utilisées conformément à leurs
conditions de licence. Les préfixes `192.0.2.0/24`, `198.51.100.0/24` et
`203.0.113.0/24` sont réservés aux exemples et au laboratoire.

## Topologie GNS3

```text
                              R1 — passerelle + DHCP autorisé
                              G0/0 trunk VLAN 10,20
                                      |
                                  Gi0/0 (trunk)
                                   SW-CORE
                              Gi0/1 /       \ Gi0/2
                         Gi0/0 trunk       trunk Gi0/0
                          SW-A                 SW-B
                     /      |             /      |       \
              Gi0/1 PC-A  Gi0/2 PC-B  Gi0/1 PC-C  Gi0/2 PC-D  Gi0/3 R2
                 VLAN10     VLAN20       VLAN10      VLAN20    serveur
                                                                DHCP test
```

Le routeur R2 fournit volontairement un deuxième jeu de réponses DHCP dans le
VLAN 10 **uniquement pour ce scénario isolé**. Son port de raccordement sur
SW-B restera un port utilisateur non fiable. Le port de confiance est le trunk
vers SW-CORE, et sur SW-CORE les trunks vers R1, SW-A et SW-B. Les ports des
clients et de R2 restent non fiables.

## Plan d’adressage

| Équipement | Interface / port | VLAN | Adresse / rôle |
|---|---|---:|---|
| R1 | G0/0.10 | 10 | Passerelle `192.0.2.1/24`, serveur DHCP autorisé |
| R1 | G0/0.20 | 20 | Passerelle `198.51.100.1/24`, serveur DHCP autorisé |
| R2 | G0/0 | 10 | `192.0.2.254/24`, serveur DHCP de test non autorisé |
| PC-A | SW-A Gi0/1 | 10 | Client DHCP |
| PC-B | SW-A Gi0/2 | 20 | Client DHCP |
| PC-C | SW-B Gi0/1 | 10 | Client utilisé pour comparer les offres |
| PC-D | SW-B Gi0/2 | 20 | Client DHCP de contrôle |

| Pool | Plage attribuable | Passerelle attendue | DNS annoncé |
|---|---|---|---|
| R1, VLAN 10 | `192.0.2.100–192.0.2.149` | `192.0.2.1` | `203.0.113.53` |
| R1, VLAN 20 | `198.51.100.100–198.51.100.149` | `198.51.100.1` | `203.0.113.53` |
| R2, test VLAN 10 | `192.0.2.201–192.0.2.239` | `192.0.2.254` | `203.0.113.53` |

Le DNS est une option annoncée, pas un serveur configuré dans ce lab. La
passerelle incorrecte du pool de test permet de reconnaître une offre de R2.

## Étape 1 — Construire et câbler la maquette

1. Ajouter R1, R2, SW-CORE, SW-A, SW-B et les quatre VPCS au même projet.
2. Relier les équipements selon le schéma; noter les noms d’interfaces réels
   de chaque image avec `show ip interface brief` ou `show interfaces status`.
3. Créer un snapshot GNS3 avant la configuration.
4. Laisser PC-A et PC-C déconnectés logiquement (pas de demande DHCP) pendant
   que les routeurs et switches sont configurés.

Dans les commandes ci-dessous, les interfaces `Gi0/x` correspondent au schéma.
Remplacer uniquement un nom d’interface si l’image choisie expose un autre
nom. Garder la correspondance des ports écrite dans le tableau de câblage.

## Étape 2 — Configurer la passerelle et le serveur DHCP autorisé sur R1

Sur R1, configurer les sous-interfaces 802.1Q et les deux pools :

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 no shutdown
!
interface GigabitEthernet0/0.10
 encapsulation dot1Q 10
 description PASSERELLE-VLAN10-POSTES
 ip address 192.0.2.1 255.255.255.0
!
interface GigabitEthernet0/0.20
 encapsulation dot1Q 20
 description PASSERELLE-VLAN20-ATELIER
 ip address 198.51.100.1 255.255.255.0
!
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp excluded-address 192.0.2.150 192.0.2.254
ip dhcp excluded-address 198.51.100.1 198.51.100.99
ip dhcp excluded-address 198.51.100.150 198.51.100.254
ip dhcp pool VLAN10-POSTES
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
 dns-server 203.0.113.53
 lease 0 2
ip dhcp pool VLAN20-ATELIER
 network 198.51.100.0 255.255.255.0
 default-router 198.51.100.1
 dns-server 203.0.113.53
 lease 0 2
end
```

Vérifier avant de continuer :

```text
R1# show ip interface brief
R1# show ip route
R1# show ip dhcp pool
```

Les deux sous-interfaces doivent être `up/up`; les réseaux des VLAN 10 et 20
doivent apparaître comme directement connectés.

## Étape 3 — Configurer le serveur DHCP de test sur R2

R2 représente un serveur non autorisé raccordé au port utilisateur SW-B Gi0/3.
Ne le relier à aucun réseau en dehors du projet :

```text
enable
configure terminal
hostname R2-DHCP-TEST
interface GigabitEthernet0/0
 description SERVEUR-DHCP-TEST-VLAN10
 ip address 192.0.2.254 255.255.255.0
 no shutdown
!
ip dhcp excluded-address 192.0.2.1 192.0.2.200
ip dhcp excluded-address 192.0.2.240 192.0.2.254
ip dhcp pool TEST-NON-AUTORISE
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.254
 dns-server 203.0.113.53
 lease 0 0 10
end
```

Ne pas configurer R2 comme serveur du VLAN 20. Son adresse de passerelle
`192.0.2.254` est volontairement distincte de la passerelle autorisée.

## Étape 4 — Créer les VLAN et trunks

Sur chacun des trois switches, créer les VLAN 10 et 20 :

```text
enable
configure terminal
vlan 10
 name POSTES
vlan 20
 name ATELIER
end
```

Sur SW-CORE, configurer les liens vers R1, SW-A et SW-B en trunk. Exemple si
les ports sont ceux du schéma :

```text
SW-CORE# configure terminal
interface range GigabitEthernet0/0 - 2
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
end
```

Sur SW-A et SW-B, configurer Gi0/0 en trunk vers SW-CORE :

```text
SW-A# configure terminal
interface GigabitEthernet0/0
 description TRUNK-VERS-SW-CORE
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
end
```

Reproduire sur SW-B. Vérifier les noms de ports et la prise en charge de
`switchport trunk allowed vlan` sur l’image IOSvL2.

Configurer les ports d’accès sur SW-A :

```text
SW-A# configure terminal
interface GigabitEthernet0/1
 description PC-A-VLAN10
 switchport mode access
 switchport access vlan 10
 no shutdown
interface GigabitEthernet0/2
 description PC-B-VLAN20
 switchport mode access
 switchport access vlan 20
 no shutdown
end
```

Configurer les ports d’accès sur SW-B, y compris le serveur de test R2 :

```text
SW-B# configure terminal
interface GigabitEthernet0/1
 description PC-C-VLAN10
 switchport mode access
 switchport access vlan 10
 no shutdown
interface GigabitEthernet0/2
 description PC-D-VLAN20
 switchport mode access
 switchport access vlan 20
 no shutdown
interface GigabitEthernet0/3
 description SERVEUR-DHCP-TEST-NON-AUTORISE
 switchport mode access
 switchport access vlan 10
 no shutdown
end
```

Avant le test, confirmer `show vlan brief`, `show interfaces trunk` et
`show interfaces status` sur les trois switches.

## Étape 5 — Observer le problème avant DHCP Snooping

À ce stade, DHCP Snooping n’est pas activé. Confirmer avec :

```text
show running-config | include dhcp snooping
```

1. Utiliser un PC-C sans bail précédent; si nécessaire, libérer l’ancien bail
   avec `ip dhcp -r` ou redémarrer uniquement ce VPCS.
2. Lancer une capture GNS3 sur le lien R2–SW-B Gi0/3 et sur l’uplink SW-B vers
   SW-CORE, puis demander une adresse une fois avec `ip dhcp`.
3. Dans les captures, filtrer `bootp` ou `dhcp` et repérer le Discover, les
   Offers, puis les Request/Acknowledgment éventuels. Sur le lien entrant de
   R2, une capture voit l’Offer avant que SW-B ne la filtre; comparer avec
   l’uplink et le port de PC-C pour vérifier si elle a traversé le switch.
4. Relever les options de chaque Offer, en particulier le serveur et le routeur
   par défaut. L’offre de R1 propose `.1`; celle de R2 propose `.254`.
5. Ne pas supposer quel bail PC-C acceptera : l’ordre d’arrivée des offres peut
   varier. La preuve recherchée est la présence des deux offres sur le segment,
   pas l’attribution d’une adresse précise.
6. Vérifier également que PC-A (VLAN 10) et PC-B (VLAN 20) reçoivent des baux
   de R1 et peuvent pinguer leur passerelle.

Si la capture n’affiche pas l’offre de R2, contrôler le pool sur R2, le port
SW-B Gi0/3, le VLAN 10 et le câble de la maquette. Ne pas augmenter le nombre
de requêtes ni connecter la maquette à un réseau externe.

## Étape 6 — Activer DHCP Snooping uniquement

Ne modifier aucune autre fonctionnalité de sécurité. Sur chacun des trois
switches, activer Snooping pour les VLAN concernés :

```text
configure terminal
ip dhcp snooping
ip dhcp snooping vlan 10,20
end
```

Définir les interfaces qui reçoivent légitimement les réponses du serveur :

**SW-CORE** — le port vers R1 et les deux trunks descendants sont fiables :

```text
SW-CORE# configure terminal
interface range GigabitEthernet0/0 - 2
 ip dhcp snooping trust
end
```

**SW-A** et **SW-B** — seul le trunk vers SW-CORE est fiable :

```text
SW-A# configure terminal
interface GigabitEthernet0/0
 ip dhcp snooping trust
end
```

Répéter sur SW-B. Ne jamais appliquer `ip dhcp snooping trust` aux ports
utilisateur, y compris le port de R2. Les ports sont non fiables par défaut;
il n’est donc pas nécessaire d’ajouter une commande `untrust`.

Si l’image n’accepte pas `ip dhcp snooping vlan 10,20`, vérifier son aide
CLI et activer les VLAN avec la syntaxe annoncée par cette image. Ne pas
remplacer silencieusement le test par une protection différente.

## Étape 7 — Refaire le test et prouver le filtrage

1. Sur PC-C, libérer son bail de test (`ip dhcp -r` si pris en charge), puis
   demander un nouveau bail avec `ip dhcp`. Répéter une seule capture sur le
   lien R2–SW-B et sur l’uplink SW-B–SW-CORE.
2. Vérifier que PC-C reçoit une adresse `192.0.2.100–149`, avec passerelle
   `192.0.2.1`. L’offre du serveur R2 ne doit pas traverser son port non fiable.
3. Refaire le renouvellement sur PC-A et PC-B. Le client VLAN 20 doit aussi
   recevoir un bail légitime de R1.
4. Depuis PC-A et PC-C, pinguer `192.0.2.1`; depuis PC-B, pinguer
   `198.51.100.1`.
5. Comparer les captures avant/après, les bindings et l’état trust de chaque
   interface. Une capture du lien R2–SW-B peut toujours montrer l’Offer de R2,
   puisqu’elle est prise avant le filtrage d’entrée; la preuve du blocage est
   que cette Offer n’est pas relayée vers le port client/l’uplink et que PC-C
   reçoit le bail autorisé. La table de bindings est construite à partir des
   échanges DHCP observés par les switches.

Sur les switches, exécuter :

```text
show ip dhcp snooping
show ip dhcp snooping binding
show ip dhcp snooping statistics
show interfaces trunk
show vlan brief
show logging
```

La syntaxe de `show ip dhcp snooping statistics` et la visibilité des compteurs
dépendent de l’image. Si cette commande n’existe pas, consigner l’absence et
utiliser les captures et `show ip dhcp snooping` comme preuves.

## Résultats attendus

- PC-A, PC-C et PC-D reçoivent des baux du pool autorisé de leur VLAN.
- La passerelle reçue par les clients du VLAN 10 est toujours `192.0.2.1`;
  celle du VLAN 20 est `198.51.100.1`.
- Les bindings associent IP, MAC, VLAN et port des clients DHCP selon les
  capacités de l’image.
- Les trunks vers l’infrastructure sont trusted; les ports de PC-A à PC-D et
  le port du serveur R2 restent untrusted.
- Avant Snooping, la capture peut montrer les offres de R1 et R2; après
  activation, les réponses entrantes sur le port non fiable de R2 sont rejetées.
- Le trafic DHCP normal, la connectivité vers les passerelles et le VLAN 20
  continuent de fonctionner.

## Analyse des écarts

| Point de contrôle | Avant Snooping | Après Snooping |
|---|---|---|
| Offre DHCP de R1 reçue | Oui | Oui, via les trunks trusted |
| Offre DHCP de R2 reçue par le client | Peut l’être | Non, port d’entrée untrusted |
| Passerelle donnée au client VLAN 10 | Peut varier entre `.1` et `.254` | `.1` |
| Binding DHCP du client | Absent ou non fourni par Snooping | Présent sur le switch d’accès après le bail |
| Port client configuré trusted | Non | Non |

Répondre dans le compte rendu : pourquoi la confiance se configure sur les
liens d’infrastructure et non « partout »? Quelles preuves montrent que le
problème est filtré sans interrompre le DHCP légitime?

## Dépannage

| Symptôme | Vérification |
|---|---|
| Aucun client ne reçoit de bail | VLAN, trunks, interface `up/up`, pools R1 et état DHCP Snooping |
| Le serveur autorisé est bloqué | Port de R1 trusted sur SW-CORE; trunk SW-CORE trusted sur chaque switch d’accès |
| PC-C reçoit encore la passerelle `.254` | Le port R2 est bien untrusted; Snooping est activé pour VLAN 10 sur SW-B; vérifier la capture après activation |
| Un seul VLAN échoue | Vérifier que le VLAN est créé, autorisé sur chaque trunk et inclus dans `ip dhcp snooping vlan` |
| Aucun binding n’apparaît | Renouveler le bail après activation et vérifier que les messages DHCP traversent les switches |
| Commande de Snooping inconnue | Vérifier les fonctions de l’image IOSvL2 ou choisir une image prise en charge |

## Remise et critères de réussite

Remettre :

1. le schéma GNS3 avec les noms de ports, VLAN et frontière trusted/untrusted;
2. les sorties `show ip dhcp snooping` et `show ip dhcp snooping binding`;
3. une capture DHCP avant et une après l’activation;
4. les paramètres obtenus par PC-A, PC-C et PC-D;
5. une courte conclusion sur la cause, la protection et les limites observées.

Le lab est réussi si les offres concurrentes sont observables avant activation,
si après activation les clients conservent uniquement la passerelle autorisée,
et si la connectivité normale des deux VLAN est maintenue.

## Retour à l’état initial

1. Créer un snapshot final seulement si tu veux conserver la configuration
   corrigée comme point de départ d’un prochain exercice.
2. Sinon, restaurer le snapshot créé avant le lab; c’est le retour arrière le
   plus sûr, car il rétablit les configurations et les bindings dynamiques.
3. Vérifier que le projet ne possède aucun lien Cloud/NAT/bridge et arrêter les
   nœuds avant de fermer le projet.
