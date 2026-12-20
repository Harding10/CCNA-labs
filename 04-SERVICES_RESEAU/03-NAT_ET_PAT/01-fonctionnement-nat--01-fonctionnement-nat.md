**Niveau de difficulté : Intermédiaire**

# Lab — Observer le fonctionnement du NAT

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, PC-A (`192.0.2.10/24`) accède au réseau de test via R1 (`10.0.0.1/30`) ; la mission porte sur « observer le fonctionnement du nat et d'observer les traductions sur R1 ».

## Objectifs

- Distinguer une adresse inside-local d’une adresse inside-global.
- Observer la traduction source et le chemin retour avec IOS.
- Comparer les tests avant et après l’activation du NAT.

## Prérequis

Packet Tracer ou GNS3, deux routeurs IOS, deux postes et un serveur de test.
Ne connectez pas la maquette à Internet. Les préfixes sont réservés aux
exemples.

## Topologie et adressage

```text
PC1 192.168.20.10 ── R1 G0/0 192.168.20.1
                       R1 G0/1 198.51.100.1 ── R2 G0/0 198.51.100.2
                                                   R2 G0/1 203.0.113.1
                                                   Serveur 203.0.113.10
```

Le serveur de test sert de destination externe simulée. PC1 utilise `R1` comme
passerelle, le serveur utilise `R2`.

## Manipulations et configuration

1. Configurez PC1 en `192.168.20.10/24`, passerelle `192.168.20.1`, et le
   serveur en `203.0.113.10/24`, passerelle `203.0.113.1`. Activez HTTP sur le
   serveur et configurez R2 :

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

   Vérifiez l’accès au serveur depuis R2 avant d’activer NAT.
2. Configurez une traduction dynamique sans surcharge sur R1 :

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
   ip access-list standard NAT-LAB
    permit 192.168.20.0 0.0.0.255
   exit
   ip nat pool LAB-PUBLIC 198.51.100.10 198.51.100.20 netmask 255.255.255.0
   ip nat inside source list NAT-LAB pool LAB-PUBLIC
   end
   ```

3. Envoyez une requête HTTP depuis PC1 vers `203.0.113.10`. Affichez les
   traductions, puis effacez-les et recommencez.
4. Pour la comparaison, retirez temporairement la commande `ip nat inside
   source list ...` en mode configuration, retestez, puis remettez-la.

## Vérification et résultats attendus

Sur R1, utilisez `show ip route`, `show ip nat translations`,
`show ip nat statistics` et `show access-lists NAT-LAB`. Avec NAT, le serveur
voit la source traduite issue du pool `198.51.100.10–20`; la réponse revient
vers cette adresse. Sans NAT, le serveur n’a pas de route vers
`192.168.20.0/24`, donc la réponse ne revient pas au poste.

## Dépannage

Avant le test, vérifiez l’IP du serveur depuis R2 et le routage aller de R1.
Une traduction n’apparaît que lorsque du trafic correspondant traverse le
routeur. Contrôlez les rôles inside/outside, l’ACL et la disponibilité d’une
adresse du pool.

## Livrable

Remettez la configuration NAT, une entrée de traduction observée et un
schéma annoté avec les adresses avant/après traduction. Expliquez pourquoi le
NAT ne remplace ni le routage ni un pare-feu.
