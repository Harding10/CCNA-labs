**Niveau de difficulté : Intermédiaire**

# Observer l’état PoE annoncé par un switch de laboratoire

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Scénario et objectif

Un AP ou téléphone de laboratoire nécessite une alimentation PoE. Vérifiez
ce que le modèle simulé permet réellement d’observer, sans raccorder ni
alimenter de matériel physique.

## Rappel minimal

Un switch PoE détecte et alimente des terminaux compatibles dans les limites
de son budget. Une simulation peut omettre la détection, les classes de
puissance ou le budget; une commande absente n’est pas une preuve de panne.

## Matériel, topologie et adressage

Packet Tracer ou GNS3, switch Cisco simulé et un PC/VPCS relié à Gi0/5.
Aucun terminal PoE physique n’est utilisé. Il n’y a pas d’adressage IP
requis pour consulter l’état d’alimentation.

Packet Tracer permet d’utiliser l’interface de l’appareil simulé; GNS3
permet seulement les commandes IOS annoncées par l’image et peut ne pas
modéliser PoE du tout.

## Étapes

1. Vérifiez le modèle du switch simulé et ses interfaces. Dans Packet
   Tracer, ouvrez le switch et relevez les capacités PoE affichées dans
   l’interface de l’appareil, si disponibles.
2. Dans IOS, essayez uniquement la commande de consultation :
   ```ios
   SW1# show power inline
   SW1# show interfaces status
   ```
   Si `show power inline` est refusée ou non implémentée, notez exactement
   « non pris en charge par cette image »; ne tentez pas d’activer ou de
   forcer l’alimentation.
3. Relevez pour Gi0/5 l’état, la puissance/classe si affichée et le budget
   total si présent. Distinguez valeur affichée, valeur absente et
   comportement simulé.
4. Comparez les observations à la documentation du modèle Cisco utilisé
   dans le cours; n’inférez aucune puissance physique à partir d’un port
   VPCS.

## Résultat, preuve et limites

Le livrable est une capture ou transcription des commandes/interfaces,
l’identification de l’image et un tableau « valeur observée / non
disponible / interprétation limitée ». Packet Tracer/GNS3 ne valident pas
une négociation électrique réelle, le câblage, la conformité ou la charge
physique.

## Dépannage et remise à zéro

Vérifiez le modèle et la syntaxe disponible avec `show ?`; si la commande
n’existe pas, consignez la limite et arrêtez l’activité de consultation.
Aucune configuration n’est modifiée : fermez la maquette sans action sur
un équipement réel ou de production.
