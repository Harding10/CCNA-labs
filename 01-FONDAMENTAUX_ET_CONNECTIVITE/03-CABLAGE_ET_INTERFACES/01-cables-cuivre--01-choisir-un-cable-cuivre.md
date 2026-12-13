**Niveau de difficulté : Intermédiaire**

# Lab — Choisir et vérifier un câble cuivre

## Objectif

Relier correctement deux équipements dans Packet Tracer et reconnaître les
limites d'une simulation de câblage.

## Manipulations

1. Dans Packet Tracer, reliez un PC à un switch, puis un switch à un routeur.
   Utilisez **Automatically Choose Connection Type** ou le type de câble
   recommandé par l'outil.
2. Relevez le type de câble sélectionné, les interfaces utilisées et l'état
   des liens après convergence.
3. Remplacez temporairement un câble valide par un type incompatible, si le
   simulateur permet ce test; relevez l'effet sur le lien.
4. Restaurez le câble fonctionnel et confirmez que le ping local reprend.
5. Comparez avec un vrai câble : Packet Tracer n'évalue pas l'intégrité
   physique, les contraintes d'installation ou la catégorie réelle.

## Résultat attendu

Le lien est actif avec le raccordement adapté au modèle et aux interfaces. Les
équipements récents peuvent prendre en charge l'auto-MDI/MDIX; le type requis
dépend de l'équipement.

## Remise

Joignez le schéma, les interfaces et le câble retenu. N'insérez pas ou ne
débranchez pas de câble dans un réseau de production.

## Atelier pratique GNS3 — Lab : Choisir et vérifier un câble cuivre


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
