**Niveau de difficulté : Intermédiaire**

# Lab — Documenter portée et média d'une liaison

## Objectif

Choisir un média pour une liaison selon la distance et les interfaces plutôt
que supposer qu'un câble convient à toute portée.

## Manipulations

1. Dessinez trois liaisons de maquette : équipement dans la même baie,
   équipement dans un autre bâtiment, et hôte de laboratoire.
2. Pour chacune, indiquez distance estimée, débit recherché, environnement
   électrique et ports disponibles.
3. Proposez cuivre ou fibre et vérifiez les limites dans la documentation du
   matériel. Pour la fibre, préciser type de transceiver et fibre compatibles.
4. Notez les hypothèses que Packet Tracer ne peut pas valider (atténuation,
   rayon de courbure, connectique, perturbations et qualité de pose).

## Résultat attendu

La recommandation est justifiée par les spécifications du matériel et le
contexte. Ne connectez pas de fibre inconnue ou active pour effectuer cet
exercice.

## Remise

Remettez le tableau des trois liaisons, le média retenu et les sources de
spécification consultées.

## Atelier pratique GNS3 — Lab : Documenter portée et média d'une liaison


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
