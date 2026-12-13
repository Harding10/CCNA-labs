**Niveau de difficulté : Junior**

# Lab — Configurer un client en DHCP

## Objectif

Demander une configuration réseau automatiquement et vérifier l'adresse, la
passerelle et le DNS reçus.

## Matériel, topologie et manipulations

Utilisez Packet Tracer avec un PC, un switch et un routeur Cisco configuré
comme serveur DHCP, ou GNS3 avec un VPCS et un routeur IOS. La maquette doit
rester isolée. Avec Packet Tracer, sélectionnez **Desktop > IP Configuration
> DHCP**; avec VPCS, lancez `ip dhcp`, puis `show ip`.

1. Relevez l'adresse, le masque/préfixe, la passerelle et le DNS reçus.
2. Vérifiez la passerelle avec `ping <adresse-de-la-passerelle>`.
3. Comparez les valeurs au pool et aux options configurés sur IOS avec
   `show ip dhcp pool` et `show ip dhcp binding`.
4. Passez temporairement le client en statique avec une adresse de test
   disponible dans la maquette, observez l’état, puis remettez-le en DHCP.
5. Renouvelez le bail uniquement dans le simulateur; ne libérez pas le bail
   d’une interface réelle.

## Résultat attendu

Les paramètres proviennent du serveur DHCP et sont cohérents avec le réseau
de la maquette. Sans bail, vérifiez l’état du service, le pool, l’interface
client et les VLAN plutôt que de tirer une conclusion à partir d’une
adresse automatique locale.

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
