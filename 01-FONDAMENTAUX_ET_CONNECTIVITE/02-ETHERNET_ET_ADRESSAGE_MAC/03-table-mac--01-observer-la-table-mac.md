**Niveau de difficulté : Junior**

# Lab — Observer l'apprentissage de la table MAC

## Objectif

Voir comment un commutateur apprend les adresses MAC à partir des trames
entrantes et choisit un port de sortie.

## Topologie

Reliez PC-A et PC-B à deux ports d'un switch Cisco, dans le même VLAN. Utilisez
par exemple les ports Fa0/1 et Fa0/2. Les PC peuvent être configurés en
`192.0.2.10/24` et `192.0.2.11/24`.

## Manipulations

1. Sur le switch, relevez `show mac address-table dynamic`.
2. Depuis PC-A, pinguez PC-B, puis relevez à nouveau la table.
3. Identifiez le port appris pour la MAC de PC-A et celle de PC-B. Si l'image
   le permet, vérifiez `show mac address-table dynamic vlan 1`.
4. Débranchez PC-B ou désactivez son port de maquette. Observez que l'entrée
   peut rester un moment avant son vieillissement; ne concluez pas qu'une MAC
   apprise prouve que le lien est encore actif.
5. Restaurez le lien et répétez le ping.

## Résultat attendu

Le switch apprend une MAC à partir de l'adresse source d'une trame et associe
cette MAC au port d'arrivée/VLAN. Si la destination est inconnue, il diffuse
la trame dans le VLAN (sauf sur le port d'entrée); une destination connue est
envoyée vers le port appris.

## Remise

Remettez les sorties avant/après trafic et un tableau MAC, VLAN, port. Le
vieillissement dépend de l'image et de sa configuration.

## Atelier pratique GNS3 — Lab — Observer l'apprentissage de la table MAC


**Scénario :** Deux postes du même VLAN échangent un ping; relevez la preuve concrète liée à l’apprentissage et la transmission Ethernet.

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
