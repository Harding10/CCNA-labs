**Niveau de difficulté : Intermédiaire**

# Sens d’application d’une ACL : entrée ou sortie

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans une maquette GNS3 isolée sans connexion Cloud/NAT, R1 filtre uniquement le trafic entre PC-A (`192.0.2.10/24`) et les hôtes de test ; la mission porte sur « sens d’application d’une acl : entrée ou sortie et de confirmer les compteurs ACL ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Distinguer in/out relativement à l’interface du routeur et choisir le point d’application qui exprime la même politique de façon vérifiable.

## Prérequis

Comprendre le chemin d’un paquet routé et lire `show ip interface`. Une maquette Packet Tracer/GNS3 à deux LAN.

## Topologie isolée

R1 relie CLIENTS `192.0.2.0/24` via G0/0 et SERVEURS `198.51.100.0/24` via G0/1. Client `.10`, serveur `.20`; le routeur est le seul chemin.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
configure terminal
ip access-list extended CLIENT-VERS-WEB
 permit tcp host 192.0.2.10 host 198.51.100.20 eq 443
 deny ip any any
! Variante A : filtre à l’arrivée depuis CLIENTS
interface GigabitEthernet0/0
 ip access-group CLIENT-VERS-WEB in
end
! Après les tests, retirer la variante A avant d’essayer B.
configure terminal
interface GigabitEthernet0/0
 no ip access-group CLIENT-VERS-WEB in
interface GigabitEthernet0/1
 ip access-group CLIENT-VERS-WEB out
end
```

## Validation

```text
show ip interface GigabitEthernet0/0
show ip interface GigabitEthernet0/1
show access-lists CLIENT-VERS-WEB
! Refaire les mêmes tests avec chaque variante.
```

### Résultats attendus

Le HTTPS client→serveur est permis dans les deux variantes. Dans A, la vérification montre l’ACL « inbound » sur G0/0; dans B, « outbound » sur G0/1. La politique est identique pour ce chemin; les compteurs indiquent le point où elle est évaluée. Le trafic d’autres chemins pourrait produire un résultat différent.

## Livrable

Présenter un diagramme avec flèches d’entrée/sortie, le même jeu de tests pour A et B, les sorties show et le choix retenu (proximité de la source pour cette ACL étendue). Enlever l’ACL et vérifier l’absence de rattachement.

## Dépannage et remise à zéro

Vérifiez `show ip interface brief`, `show access-lists` et `show running-config | section interface`. Depuis les VPCS, comparez un flux censé être autorisé à un flux censé être bloqué; les compteurs ACL doivent évoluer sur la bonne liste. Si les compteurs restent à zéro, contrôlez l'interface, le sens `in/out`, l'ordre des règles et le `deny` implicite. Pour repartir proprement, restaurez un snapshot GNS3 ou redémarrez le routeur de lab sans sauvegarder.
