# Corrigé de laboratoire : VLAN, VTP et trunks

![Topologie du laboratoire VLAN, VTP et trunks](../image/05-lab.png)

## Objectif

Reproduire la topologie de l’image, créer deux VLAN, distribuer leur
configuration avec VTP et permettre la communication entre les deux réseaux
grâce au routeur R1.

## Topologie et plan d’adressage

| VLAN | Nom | Réseau / masque | Passerelle |
|---|---|---|---|
| 10 | ENG | `10.10.10.0/24` (`255.255.255.0`) | `10.10.10.1` |
| 20 | SALE | `10.10.20.0/24` (`255.255.255.0`) | `10.10.20.1` |

| Équipement | VLAN | Adresse IP | Passerelle |
|---|---:|---|---|
| PC1 (ENG1) | 10 | `10.10.10.10/24` | `10.10.10.1` |
| PC2 (ENG2) | 10 | `10.10.10.11/24` | `10.10.10.1` |
| PC6 (ENG3) | 10 | `10.10.10.12/24` | `10.10.10.1` |
| PC3 (SALE1) | 20 | `10.10.20.10/24` | `10.10.20.1` |
| PC4 (SALE2) | 20 | `10.10.20.11/24` | `10.10.20.1` |
| PC5 (SALE3) | 20 | `10.10.20.12/24` | `10.10.20.1` |

Les nombres bleus de l’image (`10.10`, `20.10`, etc.) sont ici interprétés
comme les derniers octets des adresses complètes ci-dessus.

### Rôles VTP

- **SW1** est le serveur VTP : les VLAN 10 et 20 y sont créés.
- **SW2** est en mode transparent : il ne synchronise pas sa base VLAN et les
  VLAN nécessaires doivent y être créés manuellement. Il relaie les annonces
  VTP reçues sur ses trunks.
- **SW3** est le client VTP : il apprend les VLAN du serveur SW1.

Les trois commutateurs doivent utiliser le même domaine et la même version
VTP. Cette correction utilise le domaine `CCNA` et VTP version 2. Si votre
image IOS ne prend pas en charge la commande `vtp version 2`, omettez-la sur
les trois commutateurs. Les noms d’interfaces peuvent aussi varier selon le
simulateur ; adaptez-les aux ports réellement affichés.

## 1. Configurer SW1, serveur VTP

Les ports indiqués par le schéma sont : `e0/1` vers PC5, `e0/2` vers PC1,
`e0/3` vers PC2 et `e0/0` vers SW2.

```text
enable
configure terminal
hostname SW1
vtp domain CCNA
vtp mode server
vtp version 2

vlan 10
 name ENG
vlan 20
 name SALE

interface e0/0
 switchport mode trunk
 no shutdown

interface e0/1
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown

interface e0/2
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown

interface e0/3
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown

end
copy running-config startup-config
```

## 2. Configurer SW2, mode transparent

D’après le schéma, `e0/0` relie SW1, `e0/1` relie SW3, `e0/2` relie R1
`g1/0` et `e0/3` relie R1 `g2/0`. SW2 étant transparent, on crée les deux
VLAN localement.

```text
enable
configure terminal
hostname SW2
vtp domain CCNA
vtp mode transparent
vtp version 2

vlan 10
 name ENG
vlan 20
 name SALE

interface e0/0
 switchport mode trunk
 no shutdown

interface e0/1
 switchport mode trunk
 no shutdown

interface e0/2
 switchport mode access
 switchport access vlan 10
 no shutdown

interface e0/3
 switchport mode access
 switchport access vlan 20
 no shutdown

end
copy running-config startup-config
```

## 3. Configurer SW3, client VTP

Les ports d’accès sont `e0/1` vers PC6, `e0/2` vers PC3 et `e0/3` vers PC4.
Le port `e0/0` est le trunk vers SW2. Le client apprend les VLAN via VTP :
il n’est donc pas nécessaire de les créer à nouveau sur SW3.

```text
enable
configure terminal
hostname SW3
vtp domain CCNA
vtp mode client
vtp version 2

interface e0/0
 switchport mode trunk
 no shutdown

interface e0/1
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 no shutdown

interface e0/2
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown

interface e0/3
 switchport mode access
 switchport access vlan 20
 spanning-tree portfast
 no shutdown

end
copy running-config startup-config
```

Les liens entre commutateurs sont configurés en trunks statiques pour que le
lab soit reproductible sans dépendre de la négociation DTP. Sur les appareils
qui prennent en charge la commande, `show interfaces trunk` permet de vérifier
qu’ils sont actifs. Pour étudier DTP séparément, on peut remplacer, sur les
deux extrémités d’un lien, `switchport mode trunk` par
`switchport mode dynamic desirable` (ou utiliser `dynamic auto` d’un côté et
`dynamic desirable` de l’autre). Deux ports en mode `dynamic auto` ne
négocient généralement pas de trunk.

## 4. Configurer le routage sur R1

Le schéma représente un lien physique par VLAN entre R1 et SW2. On utilise
donc des interfaces de routeur distinctes plutôt qu’un trunk et des
sous-interfaces. Les adresses `g1/0` et `g2/0` doivent correspondre aux
connexions montrées dans votre simulateur.

```text
enable
configure terminal
hostname R1

interface g1/0
 description Passerelle VLAN 10 ENG
 ip address 10.10.10.1 255.255.255.0
 no shutdown

interface g2/0
 description Passerelle VLAN 20 SALE
 ip address 10.10.20.1 255.255.255.0
 no shutdown

end
copy running-config startup-config
```

Si le routeur ou le simulateur n’a qu’un seul lien vers SW2, il faut plutôt
configurer un trunk et des sous-interfaces 802.1Q sur R1 ; ce n’est pas le
câblage représenté ici.

## 5. Configurer les PC

Sur chaque VPCS, saisir l’adresse et la passerelle correspondantes :

```text
PC1> ip 10.10.10.10/24 10.10.10.1
PC2> ip 10.10.10.11/24 10.10.10.1
PC6> ip 10.10.10.12/24 10.10.10.1
PC3> ip 10.10.20.10/24 10.10.20.1
PC4> ip 10.10.20.11/24 10.10.20.1
PC5> ip 10.10.20.12/24 10.10.20.1
```

La syntaxe VPCS peut varier selon sa version. Utilisez `show ip` sur chaque PC
pour vérifier la configuration.

## 6. Vérifications

Sur SW1, SW2 et SW3 :

```text
show vlan brief
show interfaces trunk
show vtp status
```

Résultats attendus :

- VLAN 10 (`ENG`) et VLAN 20 (`SALE`) sont présents sur les trois
  commutateurs. SW2 les possède parce qu’ils ont été créés localement.
- Les liens SW1–SW2 et SW2–SW3 sont des trunks et transportent les VLAN 10 et
  20.
- SW1 est serveur, SW2 transparent et SW3 client ; les équipements partagent
  le domaine `CCNA`.

Sur R1 :

```text
show ip interface brief
```

Les interfaces `g1/0` et `g2/0` doivent être actives (`up/up`). Depuis les
PC, tester d’abord la passerelle locale, puis un PC du même VLAN et enfin un
PC de l’autre VLAN :

```text
PC1> ping 10.10.10.1
PC1> ping 10.10.10.11
PC1> ping 10.10.20.10
```

Les trois tests doivent réussir. Si le premier échoue, vérifier le port
d’accès, le VLAN, l’adresse IP et l’état de l’interface du routeur. Si seuls
les tests entre VLAN échouent, vérifier les deux interfaces de R1 ainsi que
les passerelles configurées sur les PC. Un premier ping peut échouer pendant
la résolution ARP ; le relancer après quelques secondes.
