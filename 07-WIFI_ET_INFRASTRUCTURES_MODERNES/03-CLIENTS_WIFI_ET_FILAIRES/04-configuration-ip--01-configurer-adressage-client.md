**Niveau de difficulté : Junior**

# TP — Configurer l’adressage IP d’un client

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Configurer un client et confirmer qu’il utilise le bon réseau, masque et routeur par défaut.

## Objectifs

- Comparer une configuration DHCP et une configuration statique.
- Configurer une adresse cohérente avec le sous-réseau.
- Vérifier l’absence de conflit et la route vers la passerelle.

## Prérequis

Calcul IPv4 élémentaire, adresse réseau/masque/passerelle. Packet Tracer/GNS3 recommandé; un poste physique n’est utilisé que sur un segment de laboratoire isolé, sans liaison à un réseau de production.

## Topologie et plan d’adressage

`PC1` — `SW1` — `R1`. Réseau `192.168.80.0/24`; R1 `192.168.80.1`, serveur `192.168.80.10`; pool DHCP `.100-.150`; adresse statique réservée au client `.20`. DNS de test `192.168.80.10` (ou service documenté par l’enseignant).

## Étapes

1. Configurer `R1`/serveur DHCP avec masque `/24`, passerelle `.1` et pool `.100-.150`, en excluant `.1-.50`.
2. Placer PC1 en DHCP; renouveler le bail dans le simulateur. Noter IP, masque, passerelle et DNS.
3. Vérifier la cohérence : l’adresse appartient à `192.168.80.0/24`, n’est ni l’adresse réseau `.0` ni le broadcast `.255`, et n’est pas réservée à un autre équipement.
4. Basculer PC1 en statique `192.168.80.20/24`, passerelle `.1` et DNS `.10`. N’effectuer ce changement que dans la maquette ou sur l’interface isolée.
5. Pinguer `.1`, puis le serveur `.10`. Restaurer DHCP et vérifier que le client obtient de nouveau une adresse du pool.
6. Dans une copie de la maquette, tester un masque incorrect, observer le symptôme, puis corriger et documenter. Ne pas provoquer de doublon IP réel.

## Vérification et résultats attendus

En DHCP, l’adresse est `.100-.150`; en statique, elle est `.20/24`. Dans les deux cas, la passerelle reste `.1`, le ping local vers celle-ci réussit et l’adresse réseau/broadcast n’est pas attribuée à un hôte.

## Livrable

Remettre le plan d’adressage, les captures de configuration DHCP/statique, les pings et une explication de l’erreur de masque simulée.

## Atelier pratique GNS3 — Configurer l’adresse d’un client VPCS

**Limite de simulation Wi-Fi :** GNS3 avec IOSv/IOSvL2 ne fournit pas de nœud radio/AP/WLC générique et ne simule ni RF, ni RSSI, ni association. Cet atelier utilise uniquement des VPCS câblés pour valider le transport Ethernet/IP; les comportements radio mentionnés se vérifient dans Packet Tracer compatible ou sur du matériel autorisé.

**Mise en place :** Dans un projet isolé, ajouter R1 (IOSv), SW1 (IOSvL2) et PC1/PC2 (VPCS); relier SW1 Gi0/0–PC1, Gi0/1–PC2, Gi0/2–R1 Gi0/0. Adapter les noms aux interfaces disponibles de l’image. Dans la console IOS de SW1, créer VLAN10 et affecter les trois ports en accès; sur R1, adresser Gi0/0. Dans les consoles VPCS, configurer les adresses ci-dessous.

```text
SW1# configure terminal
SW1(config)# vlan 10
SW1(config-vlan)# name LAB
SW1(config-vlan)# exit
SW1(config)# interface range gi0/0 - 2
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 10
SW1(config-if-range)# no shutdown
SW1(config)# end
R1# configure terminal
R1(config)# interface g0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
R1(config-if)# end
PC1> ip 192.0.2.10/24 192.0.2.1
PC2> ip 192.0.2.20/24 192.0.2.1
```

**Manipulation :** Connecter PC1 à SW1 Gi0/0 dans VLAN10; sur PC1 saisir `ip 192.0.2.10/24 192.0.2.1`; R1 Gi0/0 porte `192.0.2.1/24`. Pour l’analogie WLAN, le câblage ne représente que le transport après association.

**Vérification et résultat attendu :**

```text
PC1> show ip
PC1> ping 192.0.2.1
R1# show ip interface brief
```

PC1 affiche `.10/24`, gateway `.1`; ping réussi. Les champs sont configurés sur VPCS, pas obtenus par association radio.

**Dépannage et remise à zéro :** Si erreur de syntaxe, utiliser l’invite `ip ?` VPCS; vérifier passerelle et masque. Reconfigurer l’adresse initiale après le test.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
