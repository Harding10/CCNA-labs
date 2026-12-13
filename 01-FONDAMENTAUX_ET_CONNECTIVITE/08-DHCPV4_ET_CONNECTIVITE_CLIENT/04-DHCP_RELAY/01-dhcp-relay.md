**Niveau de difficulté : Junior**

# Lab 02 — Relayer DHCP vers un autre réseau

## Objectif

Configurer `ip helper-address` et observer comment le routeur relaie les
requêtes DHCP entre le réseau client et le réseau du serveur.

## Prérequis

Avoir terminé [le lab DHCP simple](../../../04-SERVICES_RESEAU/01-DHCPV4/01-POOL_DHCP/01-dhcp-simple.md). Cette maquette sépare
le serveur DHCP des clients pour observer le rôle du relais.

## Topologie

```text
Serveur DHCP ── SW1 ── R1 G0/0
                         G0/1 ── SW2 ── PC-A
```

| Équipement | Adresse |
|---|---|
| R1 G0/0 côté serveur | `192.0.2.1/24` |
| Serveur DHCP | `192.0.2.10/24`, passerelle `192.0.2.1` |
| R1 G0/1 côté clients | `198.51.100.1/24` |
| Pool à distribuer | `198.51.100.100–198.51.100.149/24` |
| Passerelle annoncée aux clients | `198.51.100.1` |

Utilisez un serveur Packet Tracer ou Linux avec un service DHCP configuré. Ces
préfixes sont réservés à la documentation et au laboratoire.

## Configuration du routeur relais

```text
enable
configure terminal
interface GigabitEthernet0/0
 description VERS-SERVEUR-DHCP
 ip address 192.0.2.1 255.255.255.0
 no shutdown
interface GigabitEthernet0/1
 description VERS-CLIENTS
 ip address 198.51.100.1 255.255.255.0
 ip helper-address 192.0.2.10
 no shutdown
end
show ip interface brief
```

Sur le serveur, créez un pool pour `198.51.100.0/24`, avec la passerelle
`198.51.100.1` et une plage `.100–.149`. Le serveur doit avoir une route de
retour vers le réseau client, normalement via `192.0.2.1`.

## Tests

1. Vérifiez le ping entre le serveur et `192.0.2.1`.
2. Configurez PC-A en DHCP et demandez un bail.
3. Vérifiez que PC-A reçoit une adresse `198.51.100.100–149/24` et la
   passerelle `198.51.100.1`.
4. Depuis PC-A, pinguez `198.51.100.1`, puis testez le serveur selon les
   routes disponibles.
5. Sur IOS, vérifiez les messages DHCP et l'état de l'interface. Sur le
   serveur, vérifiez que le bail a été créé.

## Panne contrôlée

Dans la maquette seulement, retirez `ip helper-address 192.0.2.10`, renouvelez
le bail et observez l'échec. Rétablissez la commande et renouvelez à nouveau.
Ne laissez pas une ancienne adresse en cache fausser le test : libérez puis
renouvelez le bail du client.

## Résultat attendu

Le client reçoit le pool du sous-réseau distant uniquement lorsque le relais
est configuré. Si le test échoue, vérifier le serveur DHCP, la passerelle et
la route de retour, l'adresse du helper et l'interface de clients.

## Atelier pratique GNS3 — Lab 02 : Relayer DHCP vers un autre réseau


**Scénario :** Un petit LAN doit attribuer automatiquement un bail IPv4 à PC-A depuis un routeur IOS.

### Topologie et mise en place

1. Ajoutez `R1 (IOSv) — SW1 (IOSvL2) — PC-A (VPCS)`; reliez R1 `Gi0/0` au switch, PC-A à un port access du même VLAN.
2. Configurez R1 et son pool ci-dessous; laissez PC-A en attente de bail avec `ip dhcp`.

### Configuration IOS / VPCS

```ios
R1# configure terminal
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# ip dhcp excluded-address 192.0.2.1 192.0.2.20
R1(config)# ip dhcp pool LAB
R1(dhcp-config)# network 192.0.2.0 255.255.255.0
R1(dhcp-config)# default-router 192.0.2.1
R1(dhcp-config)# end
```

VPCS `ip dhcp`/`show ip` doit afficher un bail `192.0.2.x/24` hors plage exclue et passerelle `192.0.2.1`; `show ip dhcp binding` doit lister le client.

### Dépannage et remise à zéro

Dépannage : vérifiez VLAN/liaison, pool et exclusion avec `show ip dhcp pool`, puis `show ip interface brief`. Sur VPCS relancez `ip dhcp`. Nettoyez le pool de test avec `no ip dhcp pool LAB` et retirez l’IP/interface avant de fermer.
