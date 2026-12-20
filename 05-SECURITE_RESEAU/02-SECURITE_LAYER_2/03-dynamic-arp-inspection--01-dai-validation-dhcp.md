**Niveau de difficulté : Avancé**

# Dynamic ARP Inspection : valider ARP avec DHCP Snooping

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un LAN GNS3 isolé, SW1 (IOSvL2) relie des VPCS de test au routeur R1 ; la mission porte sur « dynamic arp inspection : valider arp avec dhcp snooping sans générer de trafic hors maquette ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Activer une validation défensive des annonces ARP sur un VLAN de laboratoire, en s’appuyant sur la base de liaisons DHCP snooping.

## Prérequis

VLAN/trunk, DHCP et ARP; commutateur Cisco compatible et deux clients DHCP. Packet Tracer peut ne pas implémenter DAI; utiliser une image IOSvL2/commutateur de labo supportée et vérifier la matrice de fonctions.

## Topologie isolée

SW1 VLAN 10: PC-A et PC-B sur Fa0/1–2 (non fiables), serveur DHCP de test sur un port d’accès dédié ou routeur R1 via Fa0/24 trunk. Seul Fa0/24 est fiable pour les réponses DHCP et ARP de l’infrastructure. Aucune connexion externe.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
configure terminal
ip dhcp snooping
ip dhcp snooping vlan 10
ip arp inspection vlan 10
interface FastEthernet0/1
 description Client DHCP-A
 switchport mode access
 switchport access vlan 10
 ip dhcp snooping limit rate 15
interface FastEthernet0/2
 description Client DHCP-B
 switchport mode access
 switchport access vlan 10
interface FastEthernet0/24
 description Trunk vers DHCP de labo
 switchport mode trunk
 ip dhcp snooping trust
 ip arp inspection trust
end
```

## Validation

```text
show ip dhcp snooping
show ip dhcp snooping binding
show ip arp inspection vlan 10
show ip arp inspection interfaces
show logging
```

### Résultats attendus

Après renouvellement DHCP des clients, les liaisons IP/MAC/VLAN/port sont présentes; les ports clients demeurent non fiables, l’uplink seul est fiable. Les trames ARP cohérentes des clients passent. Ne pas injecter d’ARP forgé: la validation se limite à l’état des tables, aux compteurs et à une configuration simulée. Les commandes trust dépendent du modèle et du rôle exact des liens.

## Livrable

Livrer la matrice VLAN/port/confiance, les sorties show et une capture de connectivité normale. Expliquer le risque d’une confiance excessive. Désactiver les fonctions ajoutées à la fin et supprimer les baux de test.

## Dépannage et remise à zéro

Vérifiez `show ip dhcp snooping`, `show ip dhcp snooping binding` et `show ip arp inspection vlan 10`. Le port montant vers le serveur DHCP doit seul être trusted; la table de bindings doit contenir l'adresse MAC/IP du VPCS. Si DAI bloque le client, contrôlez VLAN, snooping et bindings avant de changer une confiance. Restaurez le snapshot pour effacer l'état dynamique.
