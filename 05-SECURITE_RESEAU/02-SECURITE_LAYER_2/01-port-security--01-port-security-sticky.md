**Niveau de difficulté : Intermédiaire**

# Port-security : limiter les MAC sur un port d’accès

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un LAN GNS3 isolé, SW1 (IOSvL2) relie des VPCS de test au routeur R1 ; la mission porte sur « port-security : limiter les mac sur un port d’accès sans générer de trafic hors maquette ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Réduire le risque de raccordement non prévu en limitant à une adresse MAC connue un port d’accès de poste, avec une réaction non destructive en mode restrict.

## Prérequis

Notions VLAN, port access et adresse MAC. Commutateur 2960 dans Packet Tracer ou IOSvL2/GNS3; deux PC de test uniquement.

## Topologie isolée

SW1 Fa0/1 relie PC-A dans VLAN 10; PC-B est réservé pour remplacer PC-A lors du test. Fa0/24 est l’uplink trunk vers R1/SW2. Topologie déconnectée de tout réseau réel.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
configure terminal
vlan 10
 name POSTES-LAB
interface FastEthernet0/1
 description Poste autorise PC-A
 switchport mode access
 switchport access vlan 10
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation restrict
 spanning-tree portfast
end
write memory
```

## Validation

```text
show port-security interface FastEthernet0/1
show port-security address
show mac address-table interface FastEthernet0/1
show interfaces status
```

### Résultats attendus

Après génération d’un trafic normal depuis PC-A, une seule MAC sticky apparaît et le compteur de violations est nul. Déconnecter PC-A puis connecter PC-B au même Fa0/1 dans cet environnement isolé: la MAC différente n’est pas admise, le port demeure actif en mode restrict et le compteur de violation augmente. Les capacités et syntaxe varient selon le modèle.

## Livrable

Joindre config, MAC apprise, état et compteurs avant/après. Revenir à l’état initial avec `shutdown`, `no switchport port-security mac-address sticky`, puis retirer les entrées apprises selon la plateforme; vérifier que le port est normal.

## Dépannage et remise à zéro

Vérifiez `show port-security interface g0/1`, `show port-security address` et l'état du port avec `show interfaces status` (la syntaxe varie selon IOSvL2). Confirmez que les VPCS sont sur des ports d'accès isolés et que la violation n'a pas mis le port en err-disable. Pour réarmer après un test, `interface g0/1`, `shutdown`, puis `no shutdown`; ne reliez aucun équipement de production. Utilisez un snapshot pour effacer les adresses sticky.
