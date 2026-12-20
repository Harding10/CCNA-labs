**Niveau de difficulté : Intermédiaire**

# Lab — Protéger les adresses statiques avec des exclusions DHCP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>

## Scénario

Une petite agence utilise le VLAN 10 sur deux zones d’accès. R1 distribue les
adresses des postes. Le serveur de fichiers, l’imprimante et la passerelle ont
des adresses statiques; une mauvaise configuration du pool pourrait attribuer
leurs adresses à des clients et provoquer un conflit. Configure les exclusions
sur R1 puis vérifie que plusieurs postes, raccordés à des switches différents,
reçoivent des baux dans la plage réservée aux clients.

## Objectif unique

Configurer et vérifier les **adresses exclues d’un pool DHCPv4 IOS**. Le VLAN,
le trunk et le pool sont le socle nécessaire au scénario; ce TP ne porte pas
sur le dépannage des trunks ni sur DHCP Snooping.

## Matériel et prérequis

- GNS3 avec un routeur IOSv, trois switches IOSvL2 et cinq nœuds VPCS.
- Connaître les commandes de base `enable`, `configure terminal`, interface,
  VLAN, trunk et adressage IPv4.
- Utiliser un projet GNS3 isolé, sans Cloud/NAT/bridge vers un réseau réel.

Les préfixes `192.0.2.0/24` et `198.51.100.0/24` sont réservés aux exemples.
Les noms d’interfaces sont à adapter après vérification sur les images choisies.

## Topologie

```text
                                    R1 G0/0.10
                                        |
                                     Gi0/0 trunk
                                     SW-CORE
                              Gi0/1 /       \ Gi0/2
                          Gi0/0 trunk       trunk Gi0/0
                           SW-A                 SW-B
                    /       |                  /   |    \
              Gi0/1       Gi0/2            Gi0/1 Gi0/2 Gi0/3
              PC-A       SRV-FICHIERS       PC-B IMPR.  PC-C
              DHCP        statique          DHCP stat.   DHCP
             VLAN 10       VLAN 10         VLAN 10 VLAN10 VLAN10
```

Le serveur et l’imprimante sont représentés par des VPCS à adresse fixe : ils
servent à vérifier la connectivité et la réservation d’adresses, pas à héberger
des services applicatifs.

## Plan d’adressage

| Équipement | Adresse | Mode | Rôle |
|---|---|---|---|
| R1 G0/0.10 | `192.0.2.1/24` | Statique | Passerelle et serveur DHCP |
| SRV-FICHIERS | `192.0.2.10/24` | Statique | Adresse d’infrastructure exclue |
| IMPRIMANTE | `192.0.2.20/24` | Statique | Adresse d’infrastructure exclue |
| PC-A, PC-B, PC-C | `192.0.2.100–149/24` | DHCP | Clients |

| Plage | Utilisation |
|---|---|
| `.1–.99` | Infrastructure, dont la passerelle, le serveur et l’imprimante |
| `.100–.149` | Pool dynamique des clients |
| `.150–.254` | Réservée, non distribuée |

## 1. Construire le projet et noter les interfaces

1. Ajouter R1, SW-CORE, SW-A, SW-B et cinq VPCS.
2. Relier les équipements selon le schéma.
3. Créer un snapshot avant configuration.
4. Sur R1, vérifier avec `show ip interface brief`; sur les switches, utiliser
   `show interfaces status`. Consigner les ports réellement utilisés.

## 2. Créer le VLAN et les trunks

Sur SW-CORE, SW-A et SW-B :

```text
enable
configure terminal
vlan 10
 name AGENCE
end
```

Sur SW-CORE, configurer les trunks vers R1, SW-A et SW-B :

```text
configure terminal
interface range GigabitEthernet0/0 - 2
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
end
```

Sur SW-A et SW-B, configurer Gi0/0 comme trunk vers SW-CORE :

```text
configure terminal
interface GigabitEthernet0/0
 description TRUNK-VERS-SW-CORE
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
end
```

Sur SW-A, affecter PC-A et le serveur statique :

```text
configure terminal
interface range GigabitEthernet0/1 - 2
 switchport mode access
 switchport access vlan 10
 no shutdown
end
```

Sur SW-B, affecter PC-B, l’imprimante et PC-C :

```text
configure terminal
interface range GigabitEthernet0/1 - 3
 switchport mode access
 switchport access vlan 10
 no shutdown
end
```

Vérifier sur chaque switch :

```text
show vlan brief
show interfaces trunk
show interfaces status
```

Ne pas continuer tant que VLAN 10 n’est pas actif et autorisé sur chacun des
trunks.

## 3. Configurer l’interface de passerelle

Sur R1, créer la sous-interface associée au VLAN 10 :

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 no shutdown
interface GigabitEthernet0/0.10
 encapsulation dot1Q 10
 description PASSERELLE-AGENCE-VLAN10
 ip address 192.0.2.1 255.255.255.0
end
```

Vérifier :

```text
show ip interface brief
show ip route connected
```

La sous-interface doit être `up/up` et le réseau `192.0.2.0/24` doit être
directement connecté.

## 4. Configurer les hôtes à adresse statique

Dans les consoles VPCS :

```text
SRV-FICHIERS> ip 192.0.2.10/24 192.0.2.1
IMPRIMANTE> ip 192.0.2.20/24 192.0.2.1
```

Contrôler avec `show ip` sur chaque VPCS. Depuis les deux hôtes, vérifier la
passerelle :

```text
ping 192.0.2.1
```

## 5. Configurer les exclusions et le pool DHCP sur R1

Exclure l’ensemble de la plage réservée à l’infrastructure et la plage
supérieure non attribuable. La plage client `.100–.149` reste la seule partie
du `/24` distribuée par ce pool :

```text
R1# configure terminal
R1(config)# ip dhcp excluded-address 192.0.2.1 192.0.2.99
R1(config)# ip dhcp excluded-address 192.0.2.150 192.0.2.254
R1(config)# ip dhcp pool AGENCE-VLAN10
R1(dhcp-config)# network 192.0.2.0 255.255.255.0
R1(dhcp-config)# default-router 192.0.2.1
R1(dhcp-config)# lease 0 2
R1(dhcp-config)# end
```

## 6. Obtenir et vérifier les baux

Sur PC-A, PC-B et PC-C :

```text
ip dhcp
show ip
```

Chaque client doit avoir une adresse distincte comprise entre `.100` et `.149`,
un masque `/24` et la passerelle `192.0.2.1`. Si VPCS conserve un ancien bail,
utiliser `ip dhcp -r` puis `ip dhcp`; si cette syntaxe n’est pas prise en
charge, redémarrer uniquement le VPCS concerné dans le projet.

Sur R1 :

```text
show ip dhcp pool
show ip dhcp binding
show ip dhcp conflict
show running-config | include ^ip dhcp excluded-address
```

Tester depuis PC-A, PC-B et PC-C :

```text
ping 192.0.2.1
ping 192.0.2.10
ping 192.0.2.20
```

## Résultats attendus

- Trois clients DHCP ont chacun un bail unique dans `.100–.149`.
- La passerelle est `192.0.2.1`.
- Les adresses statiques `.10` et `.20` ne figurent pas dans
  `show ip dhcp binding`.
- Les trois clients atteignent la passerelle, le serveur statique et
  l’imprimante.
- `show ip dhcp pool` montre des adresses libres; aucun conflit n’est signalé.

Une exclusion empêche seulement le serveur DHCP IOS de distribuer les adresses
concernées. Elle n’empêche pas un administrateur de configurer manuellement la
même adresse sur un autre hôte.

## Dépannage guidé

| Symptôme | Vérifier dans cet ordre |
|---|---|
| Pas de bail sur un client | Câble, port d’accès, VLAN 10, trunks, sous-interface `up/up`, pool |
| Un client ne joint pas la passerelle | Adresse/masque, `show vlan brief`, `show interfaces trunk` |
| Une adresse d’infrastructure apparaît dans les baux | Exclusions sur R1, autre serveur DHCP sur le VLAN, ancien bail client |
| `.10` ou `.20` n’est pas joignable | Configuration VPCS statique, port/VLAN, ping local puis passerelle |
| Un bail est hors plage attendue | Pool concurrent, baux précédents, exclusions et configuration effective de R1 |

## Livrable

Remettre :

1. un schéma annoté avec les interfaces et le VLAN;
2. les adresses reçues par PC-A, PC-B et PC-C;
3. les adresses statiques du serveur et de l’imprimante;
4. les sorties `show ip dhcp pool`, `show ip dhcp binding` et les exclusions;
5. une courte explication de la différence entre réservation statique sur un
   hôte et exclusion configurée sur le serveur DHCP.

## Retour à l’état initial

Restaurer le snapshot GNS3 créé au début si le projet doit être remis à zéro.
Sinon, conserver cette configuration comme base pour le prochain lab; ne pas
brancher la maquette à un réseau externe.
