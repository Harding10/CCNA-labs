**Niveau de difficulté : Avancé**

# TP 04 — EtherChannel LACP avec redondance vérifiable

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

- **Niveau / durée :** intermédiaire, 60 min
- **Outils :** Packet Tracer (2960) ou GNS3 (IOSvL2)
- **But :** agréger deux liens en un Port-channel LACP, puis vérifier le service
  lorsqu’un membre tombe.

## Topologie et adressage

```text
PC-A -- S1 Fa0/1       Gi0/1 ===== Gi0/1 S2 -- Fa0/1 PC-B
                       Gi0/2 ===== Gi0/2
                 Po1 : trunk VLAN 10
```

| Hôte | VLAN | Adresse / masque | Passerelle |
|---|---:|---|---|
| PC-A | 10 | 192.0.2.11/24 | aucune |
| PC-B | 10 | 192.0.2.12/24 | aucune |

Configurez les deux hôtes en statique. Les deux liens doivent avoir même
vitesse/duplex et être compatibles avec LACP.

## Configuration

Sur S1 et S2, appliquez le même bloc :

```text
enable
configure terminal
vlan 10
 name LAB-CHANNEL
interface range gigabitEthernet 0/1 - 2
 switchport mode trunk
 switchport trunk allowed vlan 10
 channel-group 1 mode active
 no shutdown
interface port-channel 1
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
end
```

Sur les plateformes où l’encapsulation est configurable, ajoutez
`switchport trunk encapsulation dot1q` avant `switchport mode trunk`. Omettez
si la commande est absente. La commande `channel-group` peut faire apparaître
Po1 automatiquement.

## Tests et panne contrôlée

1. Vérifiez sur les deux switches :

   ```text
   show etherchannel summary
   show lacp neighbor
   show interfaces port-channel 1
   show interfaces trunk
   ```

   Attendu : Po1 est en service et `Gi0/1`, `Gi0/2` sont membres agrégés
   (marqués `P` dans les IOS courants).
2. Pinguez PC-A↔PC-B. Puis maintenez des pings continus si le simulateur
   l’autorise et arrêtez un membre, par exemple `Gi0/1` sur S1 :

   ```text
   configure terminal
   interface gigabitEthernet 0/1
    shutdown
   end
   show etherchannel summary
   ```

   Po1 doit rester actif sur le membre restant et PC-A↔PC-B doit continuer
   (une perte de paquet pendant la bascule est possible).
3. **Corriger/rétablir :** réactivez `Gi0/1` sur S1 avec `no shutdown`.
   Vérifiez que les deux membres redeviennent agrégés et que les pings répondent.

Si le canal ne monte pas, comparez les deux côtés : VLAN, mode trunk, liste
autorisée, vitesse/duplex, groupe 1 et LACP `active`. Deux côtés `passive` ne
démarrent pas la négociation. Ne mélangez pas LACP et PAgP.

## Validation à conserver

- [ ] PC-A↔PC-B répond via Po1.
- [ ] Les deux ports sont agrégés avant et après le test.
- [ ] Po1 reste opérationnel et le ping survit à la coupure d’un membre.

## Atelier pratique GNS3 — TP 04 : EtherChannel LACP avec redondance vérifiable


**Scénario :** Deux switches sont reliés par deux liens parallèles; regroupez-les en LACP pour éviter une boucle et observer le port-channel.

### Topologie et mise en place

1. Ajoutez deux IOSvL2 `S1` et `S2`; reliez `Gi0/0`↔`Gi0/0` et `Gi0/1`↔`Gi0/1`. Ajoutez PC-A sur S1 et PC-B sur S2, dans le VLAN 10. Vérifiez les noms de ports.
2. Créez VLAN 10 sur les deux switches, configurez les ports d’accès des PC en VLAN 10, puis configurez les deux extrémités de façon identique :

### Configuration IOS / VPCS

```ios
S1(config)# vlan 10
S1(config-vlan)# exit
S1(config)# interface range gi0/0 - 1
S1(config-if-range)# switchport mode trunk
S1(config-if-range)# channel-group 1 mode active
S1(config)# interface port-channel 1
S1(config-if)# switchport mode trunk
S2(config)# vlan 10
S2(config-vlan)# exit
S2(config)# interface range gi0/0 - 1
S2(config-if-range)# switchport mode trunk
S2(config-if-range)# channel-group 1 mode active
S2(config)# interface port-channel 1
S2(config-if)# switchport mode trunk
```

`show etherchannel summary` doit afficher Po1 en `SU` (Layer 2) et les deux membres `P`; `show interfaces trunk` liste Po1. Les VPCS (par ex. `192.0.2.10/24` et `.20/24`) se pinguent.

### Dépannage et remise à zéro

Dépannage : mêmes ports, mode/trunk, VLAN et protocole LACP (`active`); inspectez `show etherchannel detail` et logs. Si IOSvL2 ne regroupe pas les liens, validez les capacités de l’image, ne forcez pas des commandes non prises en charge. Supprimez les groupes (`no channel-group 1`) aux deux côtés puis le Po1.
