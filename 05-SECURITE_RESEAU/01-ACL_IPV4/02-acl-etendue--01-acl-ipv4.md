**Niveau de difficulté : Intermédiaire**

# Lab 02 — ACL IPv4 standard et étendue

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>

## Scénario

Dans une maquette GNS3 isolée sans connexion Cloud/NAT, R1 filtre uniquement le trafic entre PC-A (`192.0.2.10/24`) et les hôtes de test ; la mission porte sur « acl ipv4 standard et étendue et de confirmer les compteurs ACL ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

## Fiche du lab

- **Durée :** 60 à 90 minutes
- **Scénario :** un routeur relie un LAN utilisateur au LAN d’un serveur de test. Les utilisateurs peuvent accéder au HTTPS du serveur, ne doivent pas utiliser Telnet vers lui, et peuvent utiliser les autres protocoles nécessaires dans ce lab. Une seconde partie limite l’accès au LAN serveur selon l’adresse source avec une ACL standard.
- **Objectifs :** rédiger une politique explicite, choisir une ACL adaptée, placer l’ACL sur l’interface et dans le sens corrects, interpréter l’ordre et le refus implicite, puis vérifier les compteurs.
- **Matériel et prérequis :** un routeur à deux interfaces, deux LAN isolés, un client et un serveur capable d’écouter en HTTPS et Telnet (ou un simulateur de paquets) ; adressage IPv4, masques génériques (wildcards) et notions TCP/ports.

## Topologie et politique

```text
Client A 192.0.2.10/24 ── G0/0  R1  G0/1 ── 198.51.100.0/24
Passerelle : 192.0.2.1                 Serveur B : 198.51.100.20/24
                                         Passerelle : 198.51.100.1
```

Politique pour les paquets allant du LAN A vers le serveur B :

1. Autoriser TCP vers le port 443 de `198.51.100.20`.
2. Refuser TCP vers le port 23 de ce serveur et journaliser ce refus.
3. Autoriser les autres paquets IP du LAN A vers le LAN du serveur.
4. Tout autre trafic entrant sur l’interface protégée reste refusé par le refus implicite de l’ACL.

L’ACL étendue est appliquée **en entrée sur G0/0** : elle filtre les paquets au moment où ils entrent dans R1 depuis le LAN A. Elle est sans état : elle n’autorise pas automatiquement les nouvelles connexions initiées depuis le LAN B vers A.

## Étapes détaillées

1. Configurer les interfaces, passerelles et routes connectées ; valider les pings et le service HTTPS avant filtrage. Vérifier également qu’un service Telnet de test répond avant l’ACL, si disponible.
2. Écrire la politique ci-dessus dans l’ordre : exceptions précises avant la règle générale.
3. Appliquer l’ACL étendue en entrée sur G0/0. Vérifier l’interface et le sens avec `show ip interface`.
4. Tester HTTPS (autorisé), Telnet vers le serveur (refusé), puis un autre protocole requis par le lab (autorisé par la règle IP générale). Répéter les essais afin d’observer les compteurs.
5. Retirer l’ACL étendue avant la deuxième partie. Créer une ACL standard autorisant uniquement `192.0.2.10` et l’appliquer en sortie sur G0/1. Tester depuis un second hôte du LAN A : tout son trafic destiné au LAN B est refusé. Cette ACL ne peut pas distinguer service ou destination.
6. Supprimer l’ACL standard et vérifier le retour à l’état initial. Ne pas laisser une ACL de démonstration active par inadvertance.

## Correction complète — ACL étendue

```text
configure terminal
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
!
interface GigabitEthernet0/1
 ip address 198.51.100.1 255.255.255.0
 no shutdown
!
ip access-list extended A-VERS-SERVEUR
 permit tcp 192.0.2.0 0.0.0.255 host 198.51.100.20 eq 443
 deny tcp 192.0.2.0 0.0.0.255 host 198.51.100.20 eq 23 log
 permit ip 192.0.2.0 0.0.0.255 198.51.100.0 0.0.0.255
!
interface GigabitEthernet0/0
 ip access-group A-VERS-SERVEUR in
end
```

Un refus implicite termine l’ACL : les flux non appariés sont rejetés, notamment ceux de `192.0.2.0/24` vers d’autres réseaux. Si la politique doit également permettre DNS, DHCP ou d’autres destinations, ajouter des autorisations ciblées avant le refus final ; ne pas supposer que la règle `permit ip` vers le LAN serveur les couvre.

Vérifier avec :

```text
show ip interface GigabitEthernet0/0
show access-lists A-VERS-SERVEUR
show ip access-lists
```

Les compteurs de la première et troisième entrées augmentent avec HTTPS et les autres flux vers le LAN serveur ; celui du refus TCP/23 augmente avec Telnet. Selon le matériel, `log` peut produire des messages asynchrones et être limité en fréquence.

## Correction complète — ACL standard

Après avoir retiré l’ACL étendue (`interface G0/0` puis `no ip access-group A-VERS-SERVEUR in` et `no ip access-list extended A-VERS-SERVEUR`), appliquer le filtre standard près du réseau de destination, en sortie de G0/1 :

```text
configure terminal
ip access-list standard A-SEUL
 permit host 192.0.2.10
 deny any log
!
interface GigabitEthernet0/1
 ip access-group A-SEUL out
end
```

Cette ACL autorise **tous les protocoles et toutes les destinations** de l’interface de sortie pour la source `.10`, et bloque toutes les autres sources qui sortent par G0/1. Une ACL standard ne peut pas cibler le port 443 : pour une politique par protocole/destination, préférer l’ACL étendue de la première partie.

## Analyse positive / négative

| Test initié depuis le LAN A | ACL étendue en entrée G0/0 | ACL standard en sortie G0/1 |
|---|---|---|
| Client `.10` vers HTTPS serveur `.20:443` | Autorisé | Autorisé |
| Client `.10` vers Telnet serveur `.20:23` | Refusé | Autorisé par la source seule |
| Autre client A vers serveur B | Autorisé par règle IP générale | Refusé par `deny any` |
| Source d’un réseau non prévu entrant G0/0 | Refus implicite | Résultat selon son passage par G0/1 et l’ACL |

Un test négatif n’est valable que si le service cible était fonctionnel avant le filtrage. Revalider l’interface, le sens et l’ordre des ACE avant de conclure qu’un compteur nul signifie que la règle ne fonctionne pas.

**Retour arrière :** retirer `ip access-group ... in/out` de chaque interface, supprimer les ACL nommées avec `no ip access-list ...`, puis confirmer l’absence d’ACL appliquée avec `show ip interface`.

## Dépannage et remise à zéro

Vérifiez `show ip interface brief`, `show access-lists` et `show running-config | section interface`. Depuis les VPCS, comparez un flux censé être autorisé à un flux censé être bloqué; les compteurs ACL doivent évoluer sur la bonne liste. Si les compteurs restent à zéro, contrôlez l'interface, le sens `in/out`, l'ordre des règles et le `deny` implicite. Pour repartir proprement, restaurez un snapshot GNS3 ou redémarrez le routeur de lab sans sauvegarder.
