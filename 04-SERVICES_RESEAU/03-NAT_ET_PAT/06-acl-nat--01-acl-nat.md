**Niveau de difficulté : Intermédiaire**

# Lab — Sélectionner les sources NAT avec une ACL

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, PC-A (`192.0.2.10/24`) accède au réseau de test via R1 (`10.0.0.1/30`) ; la mission porte sur « sélectionner les sources nat avec une acl et d'observer les traductions sur R1 ».

## Objectifs

- Faire correspondre une ACL standard aux seules sources autorisées pour NAT.
- Vérifier qu’une source non sélectionnée n’est pas traduite.
- Distinguer une ACL de sélection NAT d’une ACL de filtrage appliquée à une
  interface.

## Prérequis

Deux routeurs IOS, deux postes internes et un serveur de test dans un
environnement Packet Tracer/GNS3 isolé.

## Topologie et adressage

```text
PC-A 192.168.20.10/24 ─┐
                       ├─ R1 G0/0 192.168.20.1
PC-B 192.168.20.30/24 ─┘    R1 G0/1 198.51.100.1 ─ R2 .2 ─ HTTP 203.0.113.10
```

Les deux postes ont passerelle `.1`; HTTP a passerelle `203.0.113.1` sur le
LAN R2. Seul `192.168.20.0/28` (hôtes `.1–.14`) doit être traduit.

## Configuration et manipulations

Configurez PC-A en `192.168.20.10/24`, PC-B en `192.168.20.30/24`, tous deux
avec passerelle `192.168.20.1`. Le serveur HTTP est `203.0.113.10/24`,
passerelle `203.0.113.1`. Configurez R2 :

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

Activez HTTP sur le serveur. La configuration R1 inclut ses interfaces et sa
route par défaut via R2 :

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
ip access-list standard SOURCES-NAT
 permit 192.168.20.0 0.0.0.15
exit
ip nat inside source list SOURCES-NAT interface GigabitEthernet0/1 overload
end
```

Depuis PC-A puis PC-B, lancez une requête HTTP vers `203.0.113.10`. Réinitialisez
la table entre les tests avec `clear ip nat translation *`.

## Vérification et résultats attendus

Sur R1 :

```text
show access-lists SOURCES-NAT
show ip nat translations
show ip nat statistics
```

PC-A (`.10`) est traduit et sa requête aboutit. PC-B (`.30`) ne correspond pas
à l’ACL, aucune entrée NAT n’apparaît pour lui et l’accès échoue, car le
réseau externe ne possède pas de route de retour vers le LAN privé.

## Dépannage

Le wildcard `0.0.0.15` sélectionne le bloc `/28`; contrôlez les compteurs ACL,
les interfaces NAT et l’ordre des commandes. Ne liez pas cette ACL à une
interface dans ce lab : ici elle sélectionne les hôtes NAT et ne filtre pas
elle-même les paquets.

## Livrable

Remettez l’ACL, les compteurs et les résultats comparés de PC-A/PC-B.
Justifiez le masque wildcard et précisez la fonction de cette ACL.
