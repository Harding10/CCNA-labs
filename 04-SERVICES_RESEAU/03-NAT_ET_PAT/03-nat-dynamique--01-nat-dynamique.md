**Niveau de difficulté : Intermédiaire**

# Lab — Allouer des adresses avec un pool de NAT dynamique

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, PC-A (`192.0.2.10/24`) accède au réseau de test via R1 (`10.0.0.1/30`) ; la mission porte sur « allouer des adresses avec un pool de nat dynamique et d'observer les traductions sur R1 ».

## Objectifs

- Associer un ACL standard à un pool d’adresses de traduction.
- Observer l’allocation dynamique et l’épuisement possible d’un pool.
- Distinguer NAT dynamique de PAT overload.

## Prérequis

Deux routeurs IOS, deux postes internes et un serveur HTTP de test dans une
maquette Packet Tracer ou GNS3 isolée. Aucun accès Internet n’est nécessaire.

## Topologie et adressage

```text
PC1 .10, PC2 .11 ── LAN 192.168.20.0/24 ── R1 G0/0 .1
                                                R1 G0/1 198.51.100.1
                                                  R2 G0/0 198.51.100.2
                                                  R2 G0/1 203.0.113.1
                                                  HTTP 203.0.113.10
```

Configurez les masques `/24`, les passerelles `.1` pour le LAN interne et
`203.0.113.1` pour le serveur. Le pool traduit vers `198.51.100.10–11`.

## Configuration et manipulations

1. Configurez PC1/PC2 en `192.168.20.10/24` et `.11/24`, passerelle
   `192.168.20.1`; configurez HTTP en `203.0.113.10/24`, passerelle
   `203.0.113.1`. Sur R2, configurez :

   ```text
   enable
   configure terminal
   interface GigabitEthernet0/0
    ip address 198.51.100.2 255.255.255.0
    no shutdown
   exit
   interface GigabitEthernet0/1
    ip address 203.0.113.1 255.255.255.0
    no shutdown
   end
   ```

   Validez HTTP depuis le réseau serveur avant les tests NAT. La configuration
   R1 ci-dessous configure ses interfaces et sa route par défaut.
2. Sur R1 :

   ```text
   enable
   configure terminal
   interface GigabitEthernet0/0
    ip address 192.168.20.1 255.255.255.0
    ip nat inside
    no shutdown
   exit
   interface GigabitEthernet0/1
    ip address 198.51.100.1 255.255.255.0
    ip nat outside
    no shutdown
   exit
   ip route 0.0.0.0 0.0.0.0 198.51.100.2
   ip access-list standard NAT-DYNAMIQUE
    permit 192.168.20.0 0.0.0.255
   exit
   ip nat pool LAB-POOL 198.51.100.10 198.51.100.11 netmask 255.255.255.0
   ip nat inside source list NAT-DYNAMIQUE pool LAB-POOL
   end
   ```

3. Lancez une requête HTTP simultanée depuis PC1 et PC2. Vérifiez la table.
   Effacez les traductions avec `clear ip nat translation *`, puis testez
   séparément un poste à la fois.

## Vérification et résultats attendus

`show ip nat translations`, `show ip nat statistics` et
`show access-lists NAT-DYNAMIQUE` montrent les hôtes concernés. Deux flux
simultanés utilisent deux adresses du pool. Sans surcharge, le pool doit
contenir assez d’adresses globales pour les traductions actives; un pool
épuisé empêche de nouvelles sessions.

## Dépannage

Vérifiez que l’ACL correspond aux sources, que les deux interfaces sont
classées inside/outside, et que le pool est libre sur le segment externe.
`show ip nat statistics` aide à voir les échecs d’allocation. Ne confondez
pas l’adresse inside-global et la destination HTTP.

## Livrable

Remettez l’ACL, la commande de pool, deux entrées de traduction et une courte
comparaison avec PAT : ce lab consomme une adresse globale par traduction
active car aucune surcharge n’est configurée.
