**Niveau de difficulté : Junior**

# Lab 03 — Tester l'état d'une interface et isoler une panne physique

## Parcours

- **Difficulté principale :** Débutant
- **Durée principale :** 45 min
- **Extension pratique :** Débutant + — 20 min
- **Prérequis :** Lab 01 ; savoir identifier l'interface utilisée.

## Mission

Faites passer une interface de l'état opérationnel à l'état défaillant de deux façons : câble débranché et désactivation logicielle. Comparez les états et les compteurs avant/après, puis restaurez le lien.

## Matériel et étapes

Packet Tracer : PC1, SW1, SW2 et deux câbles. Reliez PC1 à SW1 puis SW1 à SW2. Notez les noms de ports et la vitesse/duplex affichés.

Sur SW1, exécutez (adaptez le port choisi) :

```text
enable
show interfaces status
show interfaces FastEthernet0/1
show ip interface brief
```

1. Relevez l'état initial et les compteurs. Débranchez PC1–SW1, attendez 5 secondes, puis relisez les commandes. Rebranchez et vérifiez le rétablissement.
2. Sur le port d'accès PC1 (Fa0/1 sur un 2960 courant), faites `configure terminal`, `interface FastEthernet0/1`, `shutdown`, `end`. Relevez l'état, puis réactivez-le avec `configure terminal`, `interface FastEthernet0/1`, `no shutdown`, `end`. Si le modèle utilise d'autres noms, remplacez Fa0/1 par le port relevé dans `show interfaces status`.
3. Comparez les deux résultats : perte de lien par absence de porteuse versus arrêt administratif. Ne désactivez pas un port de réseau de production.
4. Sur PC1, vérifiez aussi l'état de sa carte : Windows `Get-NetAdapter`; Linux `ip link show` et (si présent) `ethtool <interface>`.

## Résolution guidée

| Observation | Action de contrôle |
|---|---|
| `connected` / `up`, erreurs stables | Le lien physique est présent ; tester ensuite l'IP |
| `notconnect` / `down` | Vérifier les deux ports, câble, alimentation et module |
| `disabled` / `administratively down` | Vérifier la configuration et réactiver seulement si voulu |
| `up` mais erreurs qui augmentent | Lire `show interfaces`/`ip -s link`, vérifier média, extrémité et paramètres |

Un lien `up` ne garantit pas la connectivité IP. L'autonégociation choisit des capacités compatibles entre extrémités. **Extension pratique :** comparez dans Packet Tracer vitesse/duplex de deux ports avec `show interfaces status`. Sur un port isolé compatible, configurez `speed auto` et `duplex auto`, relisez l'état, puis restaurez cette configuration après tout essai. Ne forcez pas des valeurs différentes sur les extrémités.

## Manipulation des médias

Dans Packet Tracer, remplacez un lien cuivre par une liaison fibre seulement si les équipements/ports le prennent en charge; relevez la présence d'un lien et le débit rapporté. Sinon, relevez dans l'interface de l'outil les médias proposés pour votre équipement et consignez exactement ce que l'outil ne simule pas. Sur un hôte réel, relevez le type de média et vitesse via `ethtool` (Linux) ou `Get-NetAdapter` (Windows) sans débrancher le réseau en service.

## À rendre

Ports utilisés, sorties avant/après, panne provoquée, diagnostic appuyé sur un indice et confirmation du rétablissement.

## Atelier pratique GNS3 — Lab 03 : Tester l'état d'une interface et isoler une panne physique

**Scénario :** Un routeur IOSv doit fournir une interface IPv4 fonctionnelle au poste de test.

### Topologie et mise en place

1. Créez `R1 (IOSv) — SW1 (IOSvL2) — PC-A (VPCS)`; notez les interfaces réelles via `show ip interface brief`.
2. Adressez l’interface LAN de R1, activez-la et attribuez au VPCS une adresse du même sous-réseau.

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# description LAN-LAB
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
```

VPCS `ip 192.0.2.10/24 192.0.2.1`, `show ip`, `ping 192.0.2.1`; R1 `show ip interface brief` doit indiquer `up/up` et l’adresse prévue.

### Dépannage et remise à zéro

Dépannage : vérifiez port/link, `no shutdown`, masque/VLAN et compteurs `show interfaces gi0/0`. Enlevez l’IP avec `default interface gi0/0` ou restaurez la configuration initiale.
