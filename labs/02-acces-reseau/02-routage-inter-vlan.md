# TP 02 — Routage inter-VLAN avec Router-on-a-Stick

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

