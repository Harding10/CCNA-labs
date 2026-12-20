**Niveau de difficulté : Intermédiaire**

# Lab 02 — Dépanner une propagation de VLAN VTP absente

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Prérequis et précaution

Réalisez d'abord le [lab VTP, VLAN et trunks](./01-vtp-et-dtp--01-vtp-vlan-trunks.md), puis
sauvegardez la configuration fonctionnelle. Cet exercice modifie le domaine
VTP : utilisez uniquement une maquette isolée, jamais un commutateur relié à
un réseau de production.

## Scénario

SW1 est serveur VTP et SW3 est client VTP. Les VLAN 10 et 20 existent sur
SW1, mais n'apparaissent plus sur SW3. Le lien inter-commutateurs est censé
être un trunk.

## Diagnostic

1. Sur les deux équipements, relevez le domaine, la version, le mode et la
   révision VTP :

   ```text
   show vtp status
   show vlan brief
   show interfaces trunk
   ```

2. Comparez les valeurs SW1/SW3 et confirmez que le lien entre eux transporte
   les VLAN requis.
3. Injectez la panne contrôlée sur SW3 en lui attribuant temporairement un
   domaine différent :

   ```text
   configure terminal
   vtp domain LAB-ERRONE
   end
   ```

4. Réexécutez `show vtp status` et `show vlan brief`. Notez la différence de
   domaine et l'absence des VLAN appris.
5. Rétablissez le domaine exact du serveur :

   ```text
   configure terminal
   vtp domain CCNA
   end
   ```

6. Vérifiez le retour de la propagation. Si elle ne revient pas, vérifiez
   ensuite le mode VTP, la version et le trunk sans augmenter artificiellement
   la révision.

## Résultat attendu

La panne est attribuée au domaine VTP différent, et les VLAN réapparaissent
sur le client après correction et convergence. Les commandes et délais
peuvent varier selon l'image IOS.

## À rendre

Présentez les sorties avant panne, pendant panne et après correction, avec
une phrase identifiant la cause. Restaurez le snapshot initial lorsque
l'exercice est terminé.

## Atelier pratique GNS3 — Lab 02 : Dépanner une propagation de VLAN VTP absente


**Scénario :** Deux switches de laboratoire doivent échanger ou isoler la base VLAN/VTP sans toucher à un réseau partagé.

### Topologie et mise en place

1. Reliez `S1 (IOSvL2) — S2 (IOSvL2)` en trunk sur `Gi0/0`; ajoutez un VPCS sur chaque extrémité. Vérifiez la version VTP supportée par l’image avec `show vtp status`.
2. Sur les deux switches, mettez le même domaine et définissez explicitement les rôles; pour une démo de DTP, le port voisin doit être compatible.

### Configuration IOS / VPCS

```ios
S1(config)# vtp domain LAB
S1(config)# vtp mode server
S1(config)# vlan 10
S1(config-vlan)# name USERS
S1(config)# interface gi0/0
S1(config-if)# switchport mode trunk
S2(config)# vtp domain LAB
S2(config)# vtp mode client
S2(config)# interface gi0/0
S2(config-if)# switchport mode trunk
```

`show vtp status`, `show vlan brief` et `show interfaces trunk` doivent confirmer domaine/rôle, VLAN 10 propagé et trunk actif (si l’image supporte cette version VTP).

### Dépannage et remise à zéro

Dépannage : contrôlez domaine, version/révision VTP, trunk et logs; ne connectez jamais ce domaine au LAN réel. Réinitialisez le projet GNS3 plutôt que de manipuler des numéros de révision sur des switches de production.
