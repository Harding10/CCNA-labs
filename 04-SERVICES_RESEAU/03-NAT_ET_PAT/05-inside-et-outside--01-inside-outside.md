**Niveau de difficulté : Intermédiaire**

# Lab — Marquer les interfaces NAT inside et outside

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, PC-A (`192.0.2.10/24`) accède au réseau de test via R1 (`10.0.0.1/30`) ; la mission porte sur « marquer les interfaces nat inside et outside et d'observer les traductions sur R1 ».

## Objectifs

- Définir les zones interne et externe sur les interfaces IOS.
- Observer l’effet d’une classification manquante ou inversée.
- Confirmer que ces marqueurs sont nécessaires à une règle NAT, mais ne
  remplacent pas une ACL de sécurité.

## Prérequis

Maquette isolée Packet Tracer/GNS3 avec deux routeurs IOS, un client privé et
un serveur HTTP de test. Utilisez les préfixes de documentation fournis.

## Topologie et adressage

```text
PC 192.168.20.10/24 ─ SW ─ R1 G0/0 192.168.20.1
                                  R1 G0/1 198.51.100.1 ─ R2 .2
                                                               R2 LAN 203.0.113.1 ─ serveur .10
```

## Manipulations et configuration

1. Configurez le client en `192.168.20.10/24`, passerelle `192.168.20.1`,
   et HTTP en `203.0.113.10/24`, passerelle `203.0.113.1`. Sur R2 :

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

   Activez HTTP sur le serveur. La configuration de R1 ci-dessous définit sa
   route par défaut via `198.51.100.2`.
2. Sur R1, saisissez la classification et une règle PAT :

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
   access-list 10 permit 192.168.20.0 0.0.0.255
   ip nat inside source list 10 interface GigabitEthernet0/1 overload
   end
   ```

3. Depuis le client, accédez au serveur. Puis, en lab seulement, retirez
   `ip nat inside` de G0/0 et testez à nouveau; remettez ensuite la commande.

## Vérification et résultats attendus

Utilisez `show ip nat statistics`, `show ip nat translations`,
`show ip interface brief` et `show running-config interface
GigabitEthernet0/0`. Avec les rôles corrects, le HTTP fonctionne et les
sessions sont traduites. Sans le marqueur inside sur le LAN, la règle
inside-source ne reconnaît pas le chemin de trafic attendu et aucune
traduction correcte n’est créée.

## Dépannage

Les rôles s’appliquent aux interfaces du routeur, pas aux hôtes. Confirmez le
câblage et les interfaces utilisées, l’état `up/up`, les adresses, la route,
l’ACL et le service. NAT n’est pas un pare-feu : il ne constitue pas à lui
seul un contrôle d’accès.

## Livrable

Remettez les commandes d’interface, la sortie de statistiques après un flux
et une brève comparaison des deux tests.
