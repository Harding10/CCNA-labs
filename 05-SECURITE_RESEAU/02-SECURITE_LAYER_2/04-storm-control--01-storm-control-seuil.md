**Niveau de difficulté : Intermédiaire**

# Storm-control : définir et vérifier un seuil conservateur

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un LAN GNS3 isolé, SW1 (IOSvL2) relie des VPCS de test au routeur R1 ; la mission porte sur « storm-control : définir et vérifier un seuil conservateur sans générer de trafic hors maquette ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Configurer un seuil de contrôle de trafic broadcast sur un port d’accès afin de réduire l’impact d’une tempête, sans générer de tempête pendant l’exercice.

## Prérequis

Connaître les compteurs d’interface et VLAN. Switch IOS/Packet Tracer/GNS3 avec syntaxe `storm-control` supportée; un poste générant uniquement du trafic normal.

## Topologie isolée

SW1 Fa0/1 relie PC-A en VLAN 10; Fa0/24 est trunk et n’est pas modifié. Maquette isolée. Le test s’appuie sur compteurs/statistiques et trafic ordinaire; aucun flood ou outil de génération de charge.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
configure terminal
interface FastEthernet0/1
 description Poste de test
 switchport mode access
 switchport access vlan 10
 storm-control broadcast level 5.00 3.00
 storm-control action trap
end
```

## Validation

```text
show storm-control FastEthernet0/1
show interfaces FastEthernet0/1 counters
show running-config interface FastEthernet0/1
show logging
```

### Résultats attendus

Le seuil supérieur est 5 % et le seuil de reprise 3 % sur les plateformes qui acceptent les seuils haut/bas. Le port reste opérationnel sous le seuil; un trap peut apparaître si la plateforme le prend en charge. Comme aucune tempête n’est produite, aucun événement de dépassement n’est attendu. Le nom exact de la commande et la sémantique du seuil dépendent du commutateur.

## Livrable

Remettre la configuration initiale, noter le modèle/IOS et les fonctions disponibles, conserver les sorties de vérification et expliquer pourquoi l’action `trap` est privilégiée à une coupure automatique pour ce test sans incident.

## Dépannage et remise à zéro

Vérifiez `show storm-control` (ou l'aide `show storm-control ?`) et l'état du port IOSvL2; la disponibilité de la commande varie selon l'image. Le seuil ne doit s'appliquer qu'au port de test. N'injectez pas de tempête de broadcast : utilisez uniquement les compteurs ou l'émulation contrôlée déjà prévue par le lab. Pour remettre à zéro, restaurez le snapshot.
