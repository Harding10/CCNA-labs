**Niveau de difficulté : Junior**

# Lab — Valider la connectivité d'un client filaire

## Objectif

Vérifier le chemin complet d'un client Ethernet, du lien physique au ping de
la passerelle et à l'accès IP distant.

## Manipulations

1. Reliez un PC et un switch; vérifiez le port et le lien.
2. Configurez le PC en DHCP avec le [pool du lab précédent](./03-serveur-dhcp-cisco--01-creer-un-pool-dhcp-ios.md).
3. Relevez adresse, masque, passerelle et DNS. Confirmez l'appartenance au
   sous-réseau.
4. Testez le ping de la passerelle, puis une adresse distante prévue dans la
   maquette.
5. Si un test échoue, vérifiez dans cet ordre : câble/lien, VLAN, bail,
   passerelle, interfaces et routes. Le ping ICMP peut être filtré; vérifiez
   les services avec leurs outils dédiés.

## Résultat attendu

Le client obtient un bail valide, atteint la passerelle et, si le routage
est configuré, la destination distante.

## Remise

Remettez les paramètres du bail, les résultats des tests et l'étape qui
localise la panne si vous en injectez une.

## Atelier pratique GNS3 — Lab : Valider la connectivité d'un client filaire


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
