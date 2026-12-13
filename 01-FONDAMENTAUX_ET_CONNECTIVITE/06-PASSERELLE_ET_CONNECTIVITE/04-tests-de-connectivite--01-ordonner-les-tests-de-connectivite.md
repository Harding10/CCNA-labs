**Niveau de difficulté : Junior**

# Ordonner les tests de connectivité dans une maquette Cisco

## Scénario

PC-A ne peut pas accéder à PC-B, situé dans un autre sous-réseau. Suivez
une progression de tests qui réduit le périmètre à diagnostiquer, sans
utiliser un poste ou un réseau réel.

## Objectif

Associer chaque test à une couche ou une étape du chemin : configuration
locale, voisin de LAN, passerelle, routage puis destination.

## Matériel, topologie et adressage

Packet Tracer ou GNS3 avec trois PC/VPCS, deux switches et un routeur :

```text
PC-A (.10) ─┐
            ├─ SW1 ─ R1 G0/0 / G0/1 ─ SW2 ─ PC-B (.10)
PC-C (.20) ─┘
```

LAN-A `192.0.2.0/24` : R1 G0/0 `.1`, PC-A `.10`, PC-C `.20`.
LAN-B `198.51.100.0/24` : R1 G0/1 `.1`, PC-B `.10`. Configurez les
passerelles des PC à `.1`. Préfixes réservés à la documentation.

Dans Packet Tracer, configurez les PC via **Desktop > IP Configuration**;
les commandes `ip` ci-dessous sont celles des VPCS sous GNS3.

## Étapes

1. Configurez les hôtes :
   ```text
   PC-A> ip 192.0.2.10/24 192.0.2.1
   PC-C> ip 192.0.2.20/24 192.0.2.1
   PC-B> ip 198.51.100.10/24 198.51.100.1
   ```
   Puis configurez R1 et vérifiez-le :
   ```ios
   R1(config)# interface g0/0
   R1(config-if)# ip address 192.0.2.1 255.255.255.0
   R1(config-if)# no shutdown
   R1(config)# interface g0/1
   R1(config-if)# ip address 198.51.100.1 255.255.255.0
   R1(config-if)# no shutdown
   R1# show ip interface brief
   R1# show ip route
   ```
2. Depuis PC-A, vérifiez l’adressage (`show ip` dans VPCS ou Desktop >
   IP Configuration dans Packet Tracer), puis testez dans cet ordre :
   ```text
   PC-A> ping 192.0.2.20
   PC-A> ping 192.0.2.1
   PC-A> ping 198.51.100.10
   ```
   Notez que le ping vers PC-C vérifie un voisin du même LAN, celui vers
   `.1` vérifie la passerelle, et le dernier vérifie le chemin routé.
3. Depuis R1, lancez `traceroute 198.51.100.10` si l’image le prend en
   charge. Dans Packet Tracer, vous pouvez également utiliser `tracert` du
   PC. Consignez les sauts visibles; ne remplacez pas la maquette par des
   commandes sur un système local.
4. Consultez `show ip route` et `show ip arp` sur R1. Associez la route
   connectée et les voisins aux tests effectués.
5. Si un test échoue, n’enchaînez pas vers le suivant avant de vérifier
   l’adresse, le masque, l’état de l’interface et la passerelle concernée.

## Résultat attendu et livrable

Les trois pings réussissent lorsque l’adressage et les liens sont corrects.
Une panne locale empêche les tests suivants; une panne de passerelle ou de
routage se manifeste plus loin dans la séquence. Remettez la chronologie,
les sorties et une phrase décrivant ce que chaque test permet d’éliminer.

## Dépannage et remise à zéro

Vérifiez les IP/mask, VLAN, câbles virtuels, `show ip interface brief` et
les routes directement connectées. Confirmez d’abord PC-A–PC-C, puis le
ping de passerelle avant le test distant. Réinitialisez la simulation et
arrêtez le projet. Un ping peut être filtré; ne concluez pas à une panne de
tous les services sur cette seule preuve.
