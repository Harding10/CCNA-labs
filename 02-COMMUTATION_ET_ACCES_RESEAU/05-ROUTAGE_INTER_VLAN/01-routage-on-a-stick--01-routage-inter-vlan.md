**Niveau de difficulté : Intermédiaire**

# TP 02 — Routage inter-VLAN avec Router-on-a-Stick

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

- **Niveau / durée :** intermédiaire, 60 min
- **Outils :** Packet Tracer ou GNS3, routeur IOS et switch L2
- **But :** faire communiquer deux VLAN par des sous-interfaces 802.1Q.

## Topologie et adressage

```text
PC-A -- S1 Fa0/1       S1 Gi0/1 ===== R1 G0/0
PC-B -- S1 Fa0/2
```

| Équipement | VLAN | Adresse / masque | Passerelle |
|---|---:|---|---|
| PC-A, S1 Fa0/1 | 10 USERS | 192.0.2.11/24 | 192.0.2.1 |
| PC-B, S1 Fa0/2 | 20 SERVERS | 198.51.100.11/24 | 198.51.100.1 |
| R1 G0/0.10 | 10 | 192.0.2.1/24 | — |
| R1 G0/0.20 | 20 | 198.51.100.1/24 | — |

Configurez les adresses et passerelles des PC statiquement. Les adresses sont
réservées à la documentation.

## Réalisation et configuration

Configurez d’abord le switch :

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

Configurez R1. Adaptez le nom de l’interface qui rejoint S1 :

```text
enable
configure terminal
interface gigabitEthernet 0/0
 no ip address
 no shutdown
interface gigabitEthernet 0/0.10
 encapsulation dot1Q 10
 ip address 192.0.2.1 255.255.255.0
interface gigabitEthernet 0/0.20
 encapsulation dot1Q 20
 ip address 198.51.100.1 255.255.255.0
end
```

Sur les switches à encapsulation configurable, `switchport trunk encapsulation
dot1q` peut être nécessaire avant la commande de mode trunk. Omettez-la si IOS
ne la reconnaît. Le parent physique du routeur n’a pas d’adresse IP.

## Tests et panne contrôlée

1. Vérifiez le trunk et les interfaces :

   ```text
   S1# show interfaces trunk
   R1# show ip interface brief
   R1# show ip route connected
   ```

2. Depuis chaque PC, pinguez d’abord sa passerelle, puis l’autre PC. Les quatre
   tests doivent réussir. Sur R1, après les pings :

   ```text
   show arp
   ```

   Les réseaux `192.0.2.0/24` et `198.51.100.0/24` doivent apparaître comme
   connectés; les entrées ARP des PC se créent avec le trafic.

3. **Injecter la panne :** sur R1, remplacez temporairement le VLAN de la
   seconde sous-interface par 30 :

   ```text
   configure terminal
   interface gigabitEthernet 0/0.20
    encapsulation dot1Q 30
   end
   ```

   Le ping de PC-B à sa passerelle doit échouer, tandis que PC-A garde l’accès
   à sa passerelle. Vérifiez `show ip interface brief`, le trunk et
   `show running-config interface gigabitEthernet 0/0.20`.

4. **Corriger :** remettez `encapsulation dot1Q 20`, retestez PC-B→passerelle,
   puis PC-A↔PC-B.

Diagnostic si le ping inter-VLAN échoue après correction : port d’accès/VLAN,
liste de VLAN du trunk, état de `G0/0`, numéro 802.1Q, IP/masque et passerelle.
Un pare-feu d’hôte peut également bloquer les requêtes ICMP.

## Validation à conserver

- [ ] Les PC joignent leur passerelle et l’autre VLAN.
- [ ] Sorties du trunk, `show ip interface brief`, routes et ARP relevées.
- [ ] Panne VLAN 30 reproduite puis corrigée; tests finaux réussis.

## Atelier pratique GNS3 — TP 02 : Routage inter-VLAN avec Router-on-a-Stick


**Scénario :** Deux postes de VLAN différents doivent échanger via une passerelle, ce qui permet d’isoler une erreur de tag ou de routage.

### Topologie et mise en place

1. Ajoutez `PC-A — SW1 — R1 (IOSv)` et `PC-B — SW1`; utilisez VLAN 10 pour PC-A et VLAN 20 pour PC-B. Le lien SW1–R1 est trunk (router-on-a-stick).
2. Dans VPCS, définissez PC-A `ip 192.0.2.10/24 192.0.2.1`, PC-B `ip 198.51.100.10/24 198.51.100.1`; créez les VLANs et ports d’accès sur SW1.

### Configuration IOS / VPCS

```ios
SW1(config)# vlan 10
SW1(config-vlan)# exit
SW1(config)# vlan 20
SW1(config)# interface gi0/0
SW1(config-if)# switchport mode trunk
SW1(config)# interface gi0/1
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 10
SW1(config-if)# no shutdown
SW1(config)# interface gi0/2
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 20
SW1(config-if)# no shutdown
R1(config)# interface gi0/0
R1(config-if)# no shutdown
R1(config)# interface gi0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 192.0.2.1 255.255.255.0
R1(config)# interface gi0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 198.51.100.1 255.255.255.0
```

`show interfaces trunk`, `show vlan brief` et R1 `show ip interface brief` doivent montrer trunk/VLANs/sous-interfaces up; chaque VPCS pingue sa passerelle puis l’autre poste.

### Dépannage et remise à zéro

Dépannage : vérifiez VLAN autorisés/native cohérente, tag 802.1Q, encapsulation, passerelles et interfaces. Pour une page SVI, adaptez la passerelle à `interface vlan 10/20` et activez `ip routing`. Réinitialisez les sous-interfaces/VLANs après le test.
