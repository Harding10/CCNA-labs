**Niveau de difficulté : Intermédiaire**

# TP 01 — VLAN et trunk 802.1Q

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

- **Niveau / durée :** débutant, 45 min
- **Outils :** Packet Tracer (2960) ou GNS3 (commutateur IOS L2)
- **But :** isoler deux groupes au niveau 2, puis transporter leurs VLAN sur deux commutateurs.

## Topologie et adressage

```text
PC-A -- S1 Fa0/1           Fa0/1 -- PC-B
          S1 Gi0/1 ===== Gi0/1 S2
PC-C -- S1 Fa0/2           Fa0/2 -- PC-D
```

Le lien `Gi0/1`–`Gi0/1` est un trunk. Utilisez les ports indiqués ou remplacez-les
partout par les ports réellement disponibles.

| Hôte | Port | VLAN | Adresse / masque | Passerelle |
|---|---|---:|---|---|
| PC-A | S1 Fa0/1 | 10 USERS | 192.0.2.11/24 | aucune |
| PC-B | S2 Fa0/1 | 10 USERS | 192.0.2.12/24 | aucune |
| PC-C | S1 Fa0/2 | 20 SERVERS | 198.51.100.11/24 | aucune |
| PC-D | S2 Fa0/2 | 20 SERVERS | 198.51.100.12/24 | aucune |

Configurez les IP statiquement sur les hôtes. Ces réseaux sont réservés à la
documentation et au laboratoire.

## Réalisation

1. Construisez le câblage et vérifiez les voyants/liens.
2. Créez les VLAN 10 et 20 sur les deux switches.
3. Configurez les ports d’hôtes en accès sur le VLAN indiqué, puis le lien
   inter-switch en trunk avec seulement les VLAN 10 et 20 autorisés.
4. Depuis PC-A, pinguez PC-B; depuis PC-C, pinguez PC-D. Les hôtes de VLAN
   différents ne doivent pas se joindre.
5. Produisez du trafic, puis relevez les VLAN, trunks et adresses MAC apprises.

## Configuration attendue

Sur **S1 et S2** (les mêmes ports d’accès sont utilisés sur chaque switch) :

```text
enable
configure terminal
vlan 10
 name USERS
vlan 20
 name SERVERS
interface fastEthernet 0/1
 switchport mode access
 switchport access vlan 10
 no shutdown
interface fastEthernet 0/2
 switchport mode access
 switchport access vlan 20
 no shutdown
interface gigabitEthernet 0/1
 switchport mode trunk
 switchport trunk allowed vlan 10,20
 no shutdown
end
```

Si l’IOS propose la commande, saisissez `switchport trunk encapsulation dot1q`
avant `switchport mode trunk`. Les switches qui ne proposent que 802.1Q n’ont
pas cette commande : omettez-la. Le VLAN natif reste VLAN 1; aucun hôte du TP
n’y est connecté.

## Tests et panne contrôlée

Sur S1 et S2 :

```text
show vlan brief
show interfaces trunk
show interfaces gigabitEthernet 0/1 switchport
show mac address-table dynamic
```

Résultat attendu : PC-A↔PC-B et PC-C↔PC-D répondent; les pings entre VLAN
échouent car aucun routage n’est configuré. Les VLAN apparaissent comme actifs,
le trunk transporte 10 et 20, et les MAC distantes sont apprises via `Gi0/1`.

**Injecter puis corriger la panne :** sur S1, retirez VLAN 20 du trunk, testez
PC-C↔PC-D et vérifiez le trunk. Puis rétablissez exactement la liste :

```text
configure terminal
interface gigabitEthernet 0/1
 switchport trunk allowed vlan 10
end
show interfaces trunk
```

```text
configure terminal
interface gigabitEthernet 0/1
 switchport trunk allowed vlan 10,20
end
```

Après correction, PC-C↔PC-D doit répondre de nouveau. Si ce n’est pas le cas,
vérifiez d’abord l’IP/masque, l’affectation des ports, l’existence du VLAN sur
les deux switches, puis la liste autorisée aux deux extrémités.

## Validation à conserver

- [ ] Les 2 paires de même VLAN répondent; les paires inter-VLAN échouent.
- [ ] `show vlan brief`, `show interfaces trunk` et table MAC relevés.
- [ ] Échec observé avec VLAN 20 retiré, puis ping rétabli après correction.

## Atelier pratique GNS3 — TP 01 — VLAN et trunk 802.1Q


**Scénario :** Deux switches transportent le VLAN 10 entre leurs ports d’accès; un trunk 802.1Q est testé puis son VLAN autorisé est contrôlé.

### Topologie et mise en place

1. Dans GNS3, reliez `S1 (IOSvL2) Gi0/0 — Gi0/0 S2 (IOSvL2)`; connectez PC-A à S1 `Gi0/1` et PC-B à S2 `Gi0/1`.
2. Créez VLAN 10 sur les deux switches; configurez VPCS `192.0.2.10/24` et `.20/24`. Si les noms d’interfaces diffèrent, adaptez les commandes à `show interfaces status`.

### Configuration IOS / VPCS

```ios
S1(config)# vlan 10
S1(config-vlan)# exit
S1(config)# interface gi0/0
S1(config-if)# switchport mode trunk
S1(config-if)# switchport trunk allowed vlan 10
S1(config)# interface gi0/1
S1(config-if)# switchport mode access
S1(config-if)# switchport access vlan 10
S2(config)# vlan 10
S2(config-vlan)# exit
S2(config)# interface gi0/0
S2(config-if)# switchport mode trunk
S2(config-if)# switchport trunk allowed vlan 10
S2(config)# interface gi0/1
S2(config-if)# switchport mode access
S2(config-if)# switchport access vlan 10
```

Sur les deux switches, `show interfaces trunk` doit lister `Gi0/0` et VLAN 10 en forwarding/allowed; `show vlan brief` confirme ports d’accès. Les VPCS se pinguent à travers le trunk.

### Dépannage et remise à zéro

En cas d’échec, comparez trunk/allowed VLAN, VLAN présent aux deux extrémités, port d’accès et état des liens (`show interfaces status`). Réautorisez VLAN 10 ou restaurez la config initiale; la commande encapsulation dot1q peut être absente sur IOSvL2, donc ne l’ajoutez pas.
