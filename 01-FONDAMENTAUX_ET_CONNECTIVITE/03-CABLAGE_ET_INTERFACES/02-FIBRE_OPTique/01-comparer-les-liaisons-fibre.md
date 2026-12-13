**Niveau de difficulté : Intermédiaire**

# Lab — Comparer une liaison fibre et une liaison cuivre

## Objectif

Comparer les caractéristiques de déploiement d'une liaison fibre et d'une
liaison cuivre à partir des ports et modules disponibles.

## Manipulations

1. Dans Packet Tracer ou sur un équipement de maquette, relevez les types de
   ports disponibles (cuivre RJ-45, SFP/SFP+ ou autres).
2. Dessinez une liaison cuivre et une liaison fibre entre deux commutateurs;
   notez les éléments nécessaires à chaque extrémité : port, transceiver et
   type de fibre compatible.
3. Vérifiez la documentation du modèle pour vitesse, portée et compatibilité.
   N'insérez pas un module dont la compatibilité n'est pas confirmée.
4. Comparez les résultats dans un tableau sans supposer qu'un simulateur
   reproduit les pertes optiques ou les contraintes de pose.

| Critère | Cuivre | Fibre |
|---|---|---|
| Connecteur/port attendu | | |
| Module nécessaire | | |
| Distance/usage prévu | | |
| Vérification réalisée | | |

## Résultat attendu

Le choix dépend des interfaces, de la distance, du débit et de
l'environnement. La fibre et le cuivre ne sont pas interchangeables sans les
ports/transceivers adaptés.

## Remise

Remettez le tableau et les références d'équipement utilisées. Ce lab est une
étude de conception; la portée exacte doit être vérifiée dans la documentation
du matériel réel.

## Atelier pratique GNS3 — Lab : Comparer une liaison fibre et une liaison cuivre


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
