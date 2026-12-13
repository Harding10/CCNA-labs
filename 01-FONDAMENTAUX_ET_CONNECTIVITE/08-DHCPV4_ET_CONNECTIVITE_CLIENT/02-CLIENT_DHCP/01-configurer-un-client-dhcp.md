**Niveau de difficulté : Junior**

# Lab — Configurer un client en DHCP

## Objectif

Demander une configuration réseau automatiquement et vérifier l'adresse, la
passerelle et le DNS reçus.

## Manipulations

1. Dans Packet Tracer, sélectionnez **Desktop > IP Configuration > DHCP**.
2. Dans une VM Linux de laboratoire, affichez l'interface avec `ip address`
   et la route avec `ip route`; configurez l'interface de la VM par
   l'interface de gestion de l'hyperviseur pour utiliser DHCP.
3. Vérifiez que le client reçoit une adresse, un préfixe/masque, une route par
   défaut et, si fourni, un serveur DNS.
4. Pinguez d'abord la passerelle; ne testez un nom DNS qu'après avoir confirmé
   la connectivité IP.
5. Comparez au mode statique, puis remettez DHCP.

Ne libérez pas le bail d'une interface réelle qui vous donne accès à distance.

## Résultat attendu

Les paramètres proviennent du serveur DHCP et sont cohérents avec le réseau
de la maquette. Une adresse `169.254.x.x` sur Windows peut signaler qu'aucun
bail n'a été obtenu, mais confirmez avec l'état du serveur et les journaux.

## Remise

Fournissez la configuration du client, le test vers la passerelle et les
options reçues.

## Atelier pratique GNS3 — Lab : Configurer un client en DHCP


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
