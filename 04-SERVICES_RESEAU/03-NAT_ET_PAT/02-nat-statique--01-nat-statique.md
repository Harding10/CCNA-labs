**Niveau de difficulté : Intermédiaire**

# Lab — Publier un serveur avec une traduction NAT statique

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, PC-A (`192.0.2.10/24`) accède au réseau de test via R1 (`10.0.0.1/30`) ; la mission porte sur « publier un serveur avec une traduction nat statique et d'observer les traductions sur R1 ».

## Objectifs

- Configurer une correspondance IPv4 privée/publique permanente.
- Vérifier l’accès entrant depuis un segment externe contrôlé.
- Lire la traduction statique dans la table IOS.

## Prérequis

Packet Tracer ou GNS3, deux routeurs Cisco IOS, un serveur HTTP et un poste
client. Maquette isolée sans Internet.

## Topologie et adressage

```text
Serveur 192.168.20.10/24 ─ R1 G0/0 192.168.20.1
                             R1 G0/1 198.51.100.1 ─ R2 G0/0 198.51.100.2
                                                        R2 G0/1 203.0.113.1
                                                        Client 203.0.113.10
```

L’adresse simulée publiée est `198.51.100.10`; elle n’est utilisée que dans
ce segment de lab. Le serveur a la passerelle `192.168.20.1`, le client
`203.0.113.1`.

## Configuration et manipulations

1. Configurez le serveur `192.168.20.10/24`, passerelle `192.168.20.1`, et le
   client `203.0.113.10/24`, passerelle `203.0.113.1`. Activez HTTP sur le
   serveur et configurez les interfaces de R1 comme ci-dessous. Sur R2 :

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
   exit
   ip route 198.51.100.10 255.255.255.255 198.51.100.1
   end
   ```
2. Configurez R1 :

   ```text
   enable
   configure terminal
   interface GigabitEthernet0/0
    description LAN-PRIVE
    ip address 192.168.20.1 255.255.255.0
    ip nat inside
    no shutdown
   exit
   interface GigabitEthernet0/1
    description LIEN-EXTERNE-LAB
    ip address 198.51.100.1 255.255.255.0
    ip nat outside
    no shutdown
   exit
   ip nat inside source static 192.168.20.10 198.51.100.10
   end
   ```

3. Depuis le client, ouvrez `http://198.51.100.10/` (ou utilisez `curl`).

## Vérification et résultats attendus

Sur R1 : `show ip nat translations`, `show ip nat statistics`,
`show ip interface brief`. Une entrée statique associe inside-local
`192.168.20.10` et inside-global `198.51.100.10`. Le client reçoit la page de
test. R2 doit avoir la route hôte simulant la présence de l’adresse globale
sur le lien.

## Dépannage

Vérifiez le service HTTP, la passerelle du serveur, la route hôte sur R2, les
adresses des interfaces et les rôles NAT. Cette maquette emploie une adresse
publique de documentation; ne publiez jamais un hôte privé réel de cette façon.

## Livrable

Remettez les commandes IOS, une entrée de table NAT et la preuve d’accès HTTP
via l’adresse simulée. Retirez la règle statique à la fin avec
`no ip nat inside source static 192.168.20.10 198.51.100.10`.
