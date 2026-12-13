**Niveau de difficulté : Junior**

# Lab — Dépanner un client qui ne reçoit pas de bail DHCP

## Objectif

Localiser la panne dans le chemin DHCP, en vérifiant le client, le LAN, le
serveur et le pool.

## Scénario

Utilisez le lab du serveur DHCP Cisco. Vérifiez d'abord le fonctionnement
normal, puis injectez un seul défaut à la fois dans la maquette :

1. Arrêter l'interface LAN du routeur.
2. Désactiver le service DHCP ou supprimer le pool de test.
3. Configurer un réseau de pool qui ne correspond pas à l'interface.
4. Épuiser volontairement la plage disponible dans le simulateur.

## Diagnostic

- Client : mode DHCP et interface active.
- L2 : lien, VLAN et port access attendus.
- Routeur : `show ip interface brief`.
- DHCP : `show ip dhcp pool`, `show ip dhcp binding`,
  `show ip dhcp conflict`.
- Simulation : rechercher Discover puis Offer/Request/Ack.

Restaurez chaque état avant d'injecter le défaut suivant. Ne connectez pas de
serveur DHCP de test au réseau d'entreprise.

## Résultat attendu

La première étape DORA absente oriente vers la zone de panne. L'absence
d'Offer peut provenir du service, du chemin L2 ou du pool; un ping seul ne
permet pas de distinguer ces causes.

## Remise

Fournissez panne, observation, cause confirmée, correction et preuve du bail
rétabli.

## Atelier pratique GNS3 — Lab : Dépanner un client qui ne reçoit pas de bail DHCP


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
