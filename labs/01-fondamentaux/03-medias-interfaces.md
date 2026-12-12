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

### Alternative locale sans Cisco : paire virtuelle Linux

Cette activité produit un lien Ethernet virtuel sans toucher au réseau réel. Linux et `iproute2` requis :

```bash
sudo ip link add lab-a type veth peer name lab-b
sudo ip link set lab-a up
sudo ip link set lab-b up
ip -br link show lab-a
ip -br link show lab-b
sudo ip link set lab-a down
ip -br link show lab-a
sudo ip link set lab-a up
ip -s link show lab-a
sudo ip link del lab-a
```

Attendu : `UP` après activation, `DOWN` après `ip link set ... down`; la suppression de l'une des extrémités retire la paire. Aucun trafic ou adresse IP n'est requis pour mesurer l'état du lien.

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
