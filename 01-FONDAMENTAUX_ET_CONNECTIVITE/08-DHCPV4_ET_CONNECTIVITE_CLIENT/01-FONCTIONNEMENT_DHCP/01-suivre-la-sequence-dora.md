**Niveau de difficulté : Junior**

# Lab — Suivre la séquence DHCP

## Objectif

Observer les étapes Discover, Offer, Request et Acknowledge (DORA) quand un
client reçoit une adresse IPv4.

## Manipulations

1. Construisez un LAN isolé avec un client configuré en DHCP et un serveur
   DHCP de Packet Tracer ou de laboratoire.
2. Activez Simulation et filtrez DHCP/BOOTP.
3. Demandez ou renouvelez le bail du client.
4. Relevez pour chaque message l'émetteur, le destinataire et l'étape DORA.
5. Relevez les options reçues : adresse, masque, passerelle, DNS et durée du
   bail lorsqu'elles sont affichées.

Ne renouvelez pas le bail d'un poste utilisé pour une connexion distante ou
critique; utilisez une VM/maquette dédiée.

## Résultat attendu

Le client diffuse une découverte, reçoit une offre, demande un bail puis
reçoit un accusé. Les détails d'affichage dépendent du simulateur.

## Remise

Remettez la séquence observée et un tableau des options du bail.

## Atelier pratique GNS3 — Lab : Suivre la séquence DHCP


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
