**Niveau de difficulté : Intermédiaire**

# Lab — Partager une adresse avec PAT overload

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, PC-A (`192.0.2.10/24`) accède au réseau de test via R1 (`10.0.0.1/30`) ; la mission porte sur « partager une adresse avec pat overload et d'observer les traductions sur R1 ».

## Objectifs

- Configurer PAT sur l’adresse d’une interface externe.
- Observer plusieurs flux privés différenciés par les ports.
- Comparer la table de traductions avant/après les requêtes.

## Prérequis

Deux routeurs IOS, deux clients et un serveur HTTP de lab dans Packet Tracer
ou GNS3. La maquette doit être isolée d’Internet.

## Topologie et adressage

```text
PC1 192.168.20.10, PC2 .11 ── R1 G0/0 .1
                                  R1 G0/1 198.51.100.1 ─ R2 G0/0 .2
                                                               R2 G0/1 203.0.113.1 ─ HTTP .10
```

Tous les réseaux utilisent `/24`; passerelles clients `.1`, serveur
`203.0.113.1`. R1 utilise une route par défaut via `198.51.100.2`.

## Configuration et manipulations

Configurez PC1/PC2 en `192.168.20.10/24` et `.11/24`, passerelle
`192.168.20.1`; le serveur HTTP en `203.0.113.10/24`, passerelle
`203.0.113.1`. Sur R2, configurez :

```text
enable
configure terminal
interface GigabitEthernet0/0
 description VERS-R1
 ip address 198.51.100.2 255.255.255.0
 no shutdown
exit
interface GigabitEthernet0/1
 description LAN-SERVEUR
 ip address 203.0.113.1 255.255.255.0
 no shutdown
end
```

Activez HTTP sur le serveur. Ajoutez ensuite sur R1 :

```text
enable
configure terminal
interface GigabitEthernet0/0
 description LAN-INSIDE
 ip address 192.168.20.1 255.255.255.0
 ip nat inside
 no shutdown
exit
interface GigabitEthernet0/1
 description LIEN-OUTSIDE-LAB
 ip address 198.51.100.1 255.255.255.0
 ip nat outside
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 198.51.100.2
ip access-list standard PAT-LAB
 permit 192.168.20.0 0.0.0.255
exit
ip nat inside source list PAT-LAB interface GigabitEthernet0/1 overload
end
```

Depuis les deux clients, chargez simultanément `http://203.0.113.10/`.
Sur R1, inspectez la table pendant les flux, puis testez
`clear ip nat translation *` et relancez les requêtes.

## Vérification et résultats attendus

`show ip nat translations`, `show ip nat statistics` et
`show access-lists PAT-LAB` montrent les paquets et sessions. Les deux
inside-local (`192.168.20.10` et `.11`) partagent inside-global
`198.51.100.1`; des ports/protocoles différencient les sessions. Les deux
clients reçoivent la page de test.

## Dépannage

Vérifiez d’abord le HTTP depuis R2, puis le routage, la correspondance ACL, la
commande overload et les rôles des interfaces. Une table vide avant génération
de trafic est normale. Les sessions peuvent expirer rapidement.

## Livrable

Remettez la configuration, les sorties de table/counters pendant le test et
expliquez comment PAT distingue plusieurs flux partageant une adresse IPv4.
