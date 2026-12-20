**Niveau de difficulté : Intermédiaire**

# Lab 02 — Dépanner l'ordre et le premier match d'une ACL

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans une maquette GNS3 isolée sans connexion Cloud/NAT, R1 filtre uniquement le trafic entre PC-A (`192.0.2.10/24`) et les hôtes de test ; la mission porte sur « dépanner l'ordre et le premier match d'une acl et de confirmer les compteurs ACL ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

## Prérequis

Avoir terminé [le lab ACL standard et étendue](./02-acl-etendue--01-acl-ipv4.md). Utilisez sa
topologie isolée et sauvegardez la configuration fonctionnelle avant les
modifications.

## Objectif

Observer que les ACE sont évaluées dans l'ordre et que le premier ACE
correspondant décide du résultat. Le scénario vérifie l'accès HTTPS permis et
Telnet refusé vers `198.51.100.20`.

## Panne contrôlée

1. Vérifiez que le service HTTPS et le service Telnet de test répondent avant
   l'ACL.
2. Dans la maquette isolée, remplacez temporairement l'ACL par les règles
   dans le mauvais ordre :

   ```text
   configure terminal
   no ip access-list extended A-VERS-SERVEUR
   ip access-list extended A-VERS-SERVEUR
    permit ip 192.0.2.0 0.0.0.255 198.51.100.0 0.0.0.255
    deny tcp 192.0.2.0 0.0.0.255 host 198.51.100.20 eq 23 log
   end
   ```

3. Testez HTTPS et Telnet depuis le client. Consultez `show access-lists
   A-VERS-SERVEUR` et expliquez pourquoi la règle de refus ne compte pas les
   connexions Telnet.
4. Recréez l'ACL avec les entrées spécifiques avant la règle générale :

   ```text
   configure terminal
   no ip access-list extended A-VERS-SERVEUR
   ip access-list extended A-VERS-SERVEUR
    permit tcp 192.0.2.0 0.0.0.255 host 198.51.100.20 eq 443
    deny tcp 192.0.2.0 0.0.0.255 host 198.51.100.20 eq 23 log
    permit ip 192.0.2.0 0.0.0.255 198.51.100.0 0.0.0.255
   end
   ```

5. Retestez les deux services et relisez les compteurs. L'ACL reste appliquée
   en entrée sur G0/0 comme dans le lab précédent.

## Résultats attendus

Avec la règle générale en premier, Telnet est permis par cette règle et
l'ACE de refus reste sans correspondance. Après correction, HTTPS reste
permis, Telnet est refusé et son compteur augmente.

## À rendre

Remettez l'ordre des ACE, les compteurs avant/après, les résultats des tests
et la configuration restaurée. Retirez l'ACL de démonstration si elle n'était
pas présente au départ.

## Dépannage et remise à zéro

Vérifiez `show ip interface brief`, `show access-lists` et `show running-config | section interface`. Depuis les VPCS, comparez un flux censé être autorisé à un flux censé être bloqué; les compteurs ACL doivent évoluer sur la bonne liste. Si les compteurs restent à zéro, contrôlez l'interface, le sens `in/out`, l'ordre des règles et le `deny` implicite. Pour repartir proprement, restaurez un snapshot GNS3 ou redémarrez le routeur de lab sans sauvegarder.
