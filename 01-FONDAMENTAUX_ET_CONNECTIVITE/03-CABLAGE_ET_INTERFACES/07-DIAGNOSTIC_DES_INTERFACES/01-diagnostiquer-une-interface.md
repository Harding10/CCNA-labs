**Niveau de difficulté : Intermédiaire**

# Lab — Diagnostiquer une interface physique

## Objectif

Suivre une séquence de vérification avant de conclure à une panne physique.

## Manipulations

1. Dans Packet Tracer, connectez deux PC via un switch et vérifiez leurs liens.
2. Sur le switch, relevez `show interfaces status` et `show interfaces
   <port>`.
3. Dans une maquette seulement, injectez une panne en débranchant le câble
   d'un PC. Comparez l'état avant/pendant/après et testez le ping local.
4. Rebranchez le câble et vérifiez le retour du lien avant de refaire le ping.
5. Remplissez la séquence : état administratif, état physique, VLAN/port,
   vitesse/duplex, compteurs, puis connectivité de bout en bout.

## Résultat attendu

Un ping en échec ne prouve pas à lui seul un défaut de câble. Il faut relier
le résultat à l'état du port, à l'adressage et au chemin testé.

## Remise

Remettez sorties de commandes avant/pendant/après panne et une cause prouvée.

## Atelier pratique GNS3 — Lab : Diagnostiquer une interface physique


**Scénario :** Vous devez valider le chemin logique entre deux postes sans confondre état virtuel du lien et qualité d’un câble physique.

### Topologie et mise en place

1. Dans GNS3, créez `PC-A (VPCS) — SW1 (IOSvL2) — PC-B (VPCS)` et reliez les deux postes à `Gi0/0` et `Gi0/1`. GNS3 ne modélise ni catégorie cuivre, brochage/connecteur, atténuation, portée ni puissance PoE : consignez ces éléments comme inspection documentaire, sans inventer de commande IOS.
2. Sur SW1 : `enable`, `show interfaces status`, puis `show interfaces gi0/0`. L’état `connected`/`up` confirme seulement le lien simulé.
3. Sur les VPCS : `ip 192.0.2.10/24` puis `ip 192.0.2.20/24`; vérifiez avec `show ip` et `ping 192.0.2.20`.

### Configuration IOS / VPCS

```ios
SW1# configure terminal
SW1(config)# interface range gi0/0 - 1
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# no shutdown
SW1(config-if-range)# end
```

`show interfaces status` doit indiquer les ports connectés; le ping VPCS doit répondre. Si un nom diffère, relevez-le dans `show ip interface brief`/`show interfaces status` et adaptez.

### Dépannage et remise à zéro

Dépannage : vérifiez câble virtuel/port, état administratif (`show interfaces`), masque et VLAN. Réinitialisez les IP VPCS avec `ip dhcp` ou arrêtez la maquette; ne concluez pas sur la conformité physique d’après GNS3.
