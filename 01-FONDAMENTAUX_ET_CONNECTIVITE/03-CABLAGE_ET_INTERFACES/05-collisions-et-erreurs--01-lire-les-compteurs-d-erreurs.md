**Niveau de difficulté : Intermédiaire**

# Lab — Lire les compteurs d'erreurs d'interface

## Objectif

Examiner les compteurs d'une interface et distinguer l'observation d'une
erreur de l'identification de sa cause.

## Manipulations

1. Dans une maquette, notez les compteurs de l'interface avec
   `show interfaces <interface>`.
2. Générez du trafic normal entre deux hôtes, puis reprenez les compteurs.
3. Comparez CRC, input errors, output errors, collisions et drops si ces
   compteurs existent sur votre modèle.
4. Réinitialisez les compteurs uniquement si la commande est prise en charge
   et dans la maquette, puis observez une période de trafic définie.
5. Associez une hausse à des pistes de diagnostic (câble, duplex, congestion,
   interface distante), sans conclure sur un compteur isolé.

## Résultat attendu

Les compteurs peuvent rester à zéro dans un simulateur. Leur interprétation
nécessite l'évolution dans le temps, le type d'interface et les journaux
associés.

## Remise

Remettez deux relevés horodatés, la variation observée et les vérifications
qui permettraient de confirmer la cause.

## Atelier pratique GNS3 — Lab : Lire les compteurs d'erreurs d'interface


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
