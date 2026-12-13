**Niveau de difficulté : Junior**

# Lab — Découper un réseau IPv4 en sous-réseaux

## Objectif

Découper un réseau en sous-réseaux de taille égale et vérifier les limites de
chaque bloc.

## Mission

Un laboratoire reçoit `192.0.2.0/24` et doit créer quatre sous-réseaux de
même taille. Pour chaque réseau, calculez réseau, première et dernière adresse
hôte, broadcast et préfixe. Attribuez ensuite une adresse à une interface de
routeur et à un PC dans deux sous-réseaux distincts.

## Validation

1. Faites les calculs à la main avant de construire la maquette; vérifiez
   ensuite les résultats avec les adresses et préfixes configurés dans le
   simulateur Cisco.
2. Configurez les deux interfaces du routeur et les hôtes dans Packet Tracer.
3. Vérifiez le ping local dans chaque sous-réseau.
4. Testez le ping inter-réseaux avant et après configuration du routage.

## Résultat attendu

Quatre blocs `/26` couvrent `192.0.2.0/24` sans chevauchement. Le ping
inter-réseaux nécessite un routeur avec une interface/passerelle appropriée
dans chacun des deux sous-réseaux.

## Remise

Remettez le tableau des quatre blocs, la topologie et les tests avant/après
routage. Les adresses utilisées sont réservées à la documentation.

## Atelier pratique GNS3 — Découper `192.0.2.0/24` en quatre `/26`

**Scénario :** Le laboratoire doit séparer deux équipes dans les premier et
deuxième blocs `/26`; calculez les limites, configurez les deux LAN et
vérifiez les adresses directement connectées.

### Matériel, topologie et plan d’adressage

Utilisez GNS3 avec deux VPCS, deux switches IOSvL2 et un routeur IOSv,
uniquement dans un projet isolé. Reliez `PC-A — SW1 — R1 G0/0` et
`R1 G0/1 — SW2 — PC-B`.

| Équipement | Adresse / préfixe | Rôle |
|---|---|---|
| R1 G0/0 | `192.0.2.1/26` | Passerelle équipe A |
| PC-A | `192.0.2.10/26` | Hôte équipe A |
| R1 G0/1 | `192.0.2.65/26` | Passerelle équipe B |
| PC-B | `192.0.2.70/26` | Hôte équipe B |

Avant de configurer, calculez les adresses réseau, plages hôtes et
broadcast des quatre blocs de `192.0.2.0/24`.

### Étapes et commandes

1. Configurez les VPCS :
   ```text
   PC-A> ip 192.0.2.10/26 192.0.2.1
   PC-B> ip 192.0.2.70/26 192.0.2.65
   PC-A> show ip
   PC-B> show ip
   ```
2. Configurez les interfaces du routeur :
   ```ios
   R1(config)# interface g0/0
   R1(config-if)# ip address 192.0.2.1 255.255.255.192
   R1(config-if)# no shutdown
   R1(config)# interface g0/1
   R1(config-if)# ip address 192.0.2.65 255.255.255.192
   R1(config-if)# no shutdown
   R1# show ip interface brief
   R1# show ip route
   ```
3. Vérifiez le ping vers chaque passerelle, puis depuis PC-A lancez
   `ping 192.0.2.70`. Les préfixes sont directement connectés à R1; aucune
   route statique n’est nécessaire.
4. Comparez les résultats calculés à `show ip route` et expliquez pourquoi
   `.64` est l’adresse réseau du deuxième bloc `/26`, pas une adresse hôte.

### Résultat, preuve et remise à zéro

La table de R1 doit afficher `192.0.2.0/26` et `192.0.2.64/26` comme réseaux
directement connectés; les deux passerelles et le ping inter-LAN répondent.
Remettez le tableau des quatre blocs, `show ip route`, `show ip interface
brief` et les résultats des pings.

### Dépannage et remise à zéro

Vérifiez que le masque est `255.255.255.192`, que chaque hôte utilise la
passerelle de son bloc et que les interfaces sont `up/up`. Réinitialisez
les VPCS aux adresses du tableau, arrêtez le projet et ne reliez pas la
maquette à un réseau réel.
