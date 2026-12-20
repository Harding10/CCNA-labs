**Niveau de difficulté : Junior**

# TP — Vérifier un client macOS

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Un poste ne joint pas sa passerelle après reconnexion; vérifier le plan d’adressage avec un hôte de substitution.

## Objectifs

- Contrôler l’association Wi-Fi et les paramètres IP sous macOS.
- Tester la connectivité locale avec les outils intégrés.
- Consigner les résultats sans exposer de secrets.

## Prérequis

Mac sous une version récente de macOS, accès à un WLAN Ethernet/Wi-Fi de laboratoire autorisé, ou maquette Packet Tracer/GNS3 pour le réseau. Les noms d’interfaces peuvent varier; vérifier l’interface active avant toute commande.

## Topologie et configuration

`MAC-LAB` — AP `LAB-MAC` — routeur/DHCP `R1`. Réseau `192.168.60.0/24`, passerelle `.1`, pool client `.100-.150`. Le SSID de test est `LAB-MAC`; une seconde maquette peut offrir un profil erroné, à corriger avant test.

## Étapes

1. Dans Réglages Système > Wi-Fi, sélectionner `LAB-MAC` et vérifier que l’état indique une connexion. Ne pas sélectionner un réseau voisin.
2. Ouvrir Terminal. Exécuter `networksetup -listallhardwareports` et identifier l’interface Wi-Fi (souvent `en0`, mais pas toujours).
3. Exécuter `ifconfig <interface>` (remplacer `<interface>` par le nom constaté) et `route -n get default`; relever adresse IPv4 et passerelle. Dans Réglages Wi-Fi > Détails, consulter également DHCP/DNS.
4. Tester `ping -c 4 127.0.0.1`, puis `ping -c 4 192.168.60.1`. Arrêter le ping avec `Ctrl-C` si nécessaire.
5. Si aucune adresse du réseau n’est attribuée, vérifier le SSID et l’état du pool DHCP sur la maquette. Renouveler le bail depuis Réglages réseau, puis répéter les contrôles.
6. Sauvegarder les observations; ne pas exporter de trousseau, profil contenant une clé ou capture affichant des informations personnelles.

## Vérification et résultats attendus

Le Mac connecté obtient une adresse `.100-.150/24`, une route par défaut via `192.168.60.1` et un ping réussi vers la passerelle. Une réponse de boucle locale seule valide TCP/IP local, pas la liaison Wi-Fi ni le chemin réseau.

## Livrable

Remettre les sorties expurgées ou un tableau équivalent (interface, IP, route, ping), les étapes de diagnostic et la cause identifiée.

## Atelier pratique GNS3 — Émuler la connectivité d’un client macOS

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

**Manipulation :** Pour le segment GNS3, utiliser VPCS PC1 comme substitut Ethernet; les interfaces radio/macOS ne sont pas émulées. Associer uniquement un AP de lab autorisé/Packet Tracer pour le volet Wi-Fi, puis câbler VPCS dans VLAN client pour reproduire l’IP.

**Vérification et résultat attendu :**

```text
PC1> show ip
PC1> ping 192.0.2.1
R1# show arp
```

PC1 possède une IP du sous-réseau et la passerelle apparaît joignable; aucune sortie VPCS ne valide les réglages macOS ou radio.

**Dépannage et remise à zéro :** Vérifier masque, passerelle et VLAN; ne pas lancer de tests sur un réseau partagé. Remettre PC1 à l’adresse de départ.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
