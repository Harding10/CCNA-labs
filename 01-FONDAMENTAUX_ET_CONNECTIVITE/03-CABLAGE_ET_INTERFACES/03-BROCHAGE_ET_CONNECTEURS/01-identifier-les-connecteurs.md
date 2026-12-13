**Niveau de difficulté : Intermédiaire**

# Lab — Identifier broches et connecteurs réseau

## Objectif

Reconnaître les connecteurs usuels et documenter une liaison sans manipuler
un câblage actif.

## Manipulations

1. À partir d'images de documentation ou de matériel hors service, identifiez
   RJ-45 cuivre, connecteurs fibre LC/SC et connecteurs série/console courants.
2. Associez chaque connecteur à son média et à son usage. Pour les ports
   console Cisco, distinguez console RJ-45/USB de port Ethernet RJ-45 :
   l'apparence du connecteur ne signifie pas la même fonction.
3. Inspectez les deux extrémités d'un câble de maquette et notez son type,
   sans forcer un connecteur ni regarder dans une fibre optique.
4. Dans le simulateur, relevez les noms de ports et comparez-les au câblage
   représenté.

## Résultat attendu

Chaque liaison est documentée avec le bon média, le bon port et le bon rôle.
Ne regardez jamais directement dans une extrémité fibre et ne déconnectez pas
un câble actif pour ce lab.

## Remise

Remettez un tableau connecteur / média / usage / précaution.

## Atelier pratique GNS3 — Lab : Identifier broches et connecteurs réseau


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
