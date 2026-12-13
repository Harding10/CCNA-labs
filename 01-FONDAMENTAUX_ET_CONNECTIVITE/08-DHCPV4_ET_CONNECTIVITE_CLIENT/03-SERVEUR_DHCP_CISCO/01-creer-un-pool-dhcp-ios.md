**Niveau de difficulté : Junior**

# Lab — Créer un serveur DHCP Cisco IOS

## Objectif

Créer un pool DHCP sur un routeur Cisco IOS, exclure les adresses réservées et
vérifier les paramètres reçus par un client.

## Prérequis

Avoir une interface routeur adressée et un client connecté au même LAN.
Adresses réservées à la documentation : LAN `192.0.2.0/24`, passerelle
`192.0.2.1`, clients `.100–.149`.

## Configuration

```text
configure terminal
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp excluded-address 192.0.2.150 192.0.2.254
ip dhcp pool LAB-LAN
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
 dns-server 192.0.2.53
 lease 0 2
end
```

Le DNS est une option annoncée; ce lab ne crée pas le serveur DNS. Adaptez
l'interface et vérifiez que l'image IOS du simulateur prend en charge le
service DHCP.

## Vérification

Configurez le client en DHCP, puis utilisez :

```text
show ip dhcp pool
show ip dhcp binding
show ip dhcp conflict
show ip interface brief
```

## Résultat attendu

Le bail appartient au pool, ne chevauche pas les exclusions et annonce la
passerelle `.1`. Le ping vers la passerelle réussit.

## Remise

Conservez configuration, bail obtenu et sorties de vérification. Restaurer la
configuration initiale après le lab.

## Atelier pratique GNS3 — Lab : Créer un serveur DHCP Cisco IOS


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
