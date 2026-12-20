**Niveau de difficulté : Junior**

# Lab — Distribuer les options DHCPv4

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans un LAN GNS3 isolé `192.0.2.0/24`, R1 fournit le service DHCP à PC-A (VPCS) ; la mission porte sur « distribuer les options dhcpv4 ».

## Objectifs

- Distribuer la passerelle, les DNS et le suffixe de recherche par DHCP.
- Vérifier la différence entre les paramètres du pool et les paramètres
  réellement reçus par un client.

## Prérequis

Un routeur Cisco IOS, un commutateur et deux clients DHCP dans Packet Tracer ou
GNS3. Le lab reste isolé. Les adresses `192.0.2.0/24` et `198.51.100.0/24`
sont des préfixes de documentation.

## Topologie et adressage

```text
PC-A, PC-B ── SW1 ── R1 G0/0 : 192.0.2.1/24
DNS simulé : 198.51.100.53 (adresse annoncée, serveur non requis pour le bail)
```

Le pool client est `.100–.199`. Les options prévues sont passerelle `.1`,
DNS `198.51.100.53` et domaine `lab.example`.

## Manipulations et configuration

1. Reliez les clients et R1 au même VLAN.
2. Configurez l’interface et le pool :

   ```text
   enable
   configure terminal
   interface GigabitEthernet0/0
    description LAN-LAB-OPTIONS
    ip address 192.0.2.1 255.255.255.0
    no shutdown
   exit
   ip dhcp excluded-address 192.0.2.1 192.0.2.99
   ip dhcp excluded-address 192.0.2.200 192.0.2.254
   ip dhcp pool LAB-OPTIONS
    network 192.0.2.0 255.255.255.0
    default-router 192.0.2.1
    dns-server 198.51.100.53
    domain-name lab.example
    lease 0 2
   end
   ```

3. Activez DHCP sur PC-A et PC-B, puis renouvelez les baux. Sous Linux, utilisez
   `sudo dhclient -r <interface>` puis `sudo dhclient <interface>` (remplacez
   `<interface>` par l’interface du lab).
4. Consultez les paramètres IP affichés par le client. Le serveur DNS annoncé
   est seulement une option : il n’est pas créé par cette configuration.

## Vérification et résultats attendus

Sur R1 :

```text
show ip dhcp pool
show ip dhcp binding
show running-config | section ip dhcp pool
```

Sur les clients, vérifiez l’adresse, le `/24`, la route par défaut et le DNS :
`ipconfig /all` sous Windows ou `ip address` et `cat /etc/resolv.conf` sous
Linux. Les clients doivent recevoir une adresse `.100–.199`, la passerelle
`192.0.2.1`, le DNS `198.51.100.53` et le suffixe `lab.example`. Le ping de
`192.0.2.1` réussit; aucune résolution DNS n’est attendue sans serveur DNS.

## Dépannage

Vérifiez que `default-router`, `dns-server` et `domain-name` sont dans le bon
pool, que le pool correspond au réseau connecté et que le bail a bien été
renouvelé. Si la passerelle répond mais pas le DNS, le lab a peut-être
simplement annoncé une adresse DNS simulée sans serveur actif.

## Livrable

Remettez la configuration du pool, les paramètres observés sur un client et
une comparaison entre ceux-ci et les options configurées. Mentionnez que
l’annonce DHCP du DNS ne garantit pas sa disponibilité.
