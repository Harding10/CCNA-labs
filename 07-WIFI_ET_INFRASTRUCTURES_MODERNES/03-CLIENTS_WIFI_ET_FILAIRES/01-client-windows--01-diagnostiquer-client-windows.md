**Niveau de difficulté : Junior**

# TP — Diagnostiquer un client Windows

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Un client prétend être connecté mais ne joint pas sa passerelle; isoler DHCP, adresse et chemin sans utiliser d’ordinateur tiers.

## Objectifs

- Examiner l’association Wi-Fi et la configuration IPv4 d’un poste Windows.
- Utiliser `ipconfig`, `netsh` et `ping` pour isoler une panne simple.
- Distinguer problème d’association, DHCP et passerelle.

## Prérequis

Windows 10/11 et un WLAN Ethernet/Wi-Fi de laboratoire; Packet Tracer convient pour le chemin réseau, les commandes Windows pouvant être simulées à l’écrit. Utiliser uniquement un SSID et un routeur/AP autorisés.

## Topologie et configuration

Client `PC-WIN` — AP `LAB-CLIENT` — routeur `R1`. Réseau `192.168.50.0/24`, passerelle `192.168.50.1`, DHCP `.100-.150`. Préparer une panne pédagogique réversible : mauvais profil SSID ou DHCP désactivé sur le serveur de laboratoire.

## Étapes

1. Associer `PC-WIN` au SSID autorisé. Vérifier l’état Wi-Fi dans Paramètres > Réseau et Internet.
2. Ouvrir un terminal et exécuter `ipconfig /all`. Noter l’interface active, l’adresse IPv4, le masque, la passerelle, le serveur DHCP et les DNS; ne pas publier les adresses d’autres réseaux.
3. Exécuter `netsh wlan show interfaces` pour relever SSID, état et qualité de signal. `netsh wlan show profiles` peut confirmer qu’un profil existe; ne jamais afficher ni exporter de clé.
4. Tester `ping 127.0.0.1`, puis `ping 192.168.50.1`. Enregistrer les réponses ou délais d’attente.
5. Si l’adresse est absente ou `169.254.x.x`, vérifier l’association et le DHCP du labo; après correction, lancer `ipconfig /release` puis `ipconfig /renew` si l’interface est en DHCP.
6. Dans la copie de la maquette, rétablir l’état nominal, renouveler le bail et refaire les tests.

## Vérification et résultats attendus

À l’état nominal, le client reçoit une adresse `.100-.150`, la passerelle `.1` répond et `netsh wlan show interfaces` indique l’état connecté/SSID `LAB-CLIENT`. L’adresse APIPA signale typiquement l’absence de bail, pas à elle seule une panne radio.

## Livrable

Remettre un tableau des commandes, résultats et interprétation, ainsi que l’étape de correction. Masquer toute clé, identifiant personnel ou adresse non liée au labo.

## Atelier pratique GNS3 — Émuler le chemin d’un client Windows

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

**Manipulation :** Dans GNS3, VPCS PC1 est un substitut filaire au poste pour vérifier le chemin IP; il ne reproduit ni Windows ni Wi-Fi. Pour les commandes Windows, conserver l’exercice natif de la page ou utiliser Packet Tracer compatible. Configurer PC1 en DHCP si service disponible, sinon adresse statique de lab.

**Vérification et résultat attendu :**

```text
PC1> show ip
PC1> ping 192.0.2.1
R1# show ip interface brief
```

VPCS affiche l’adresse/masque/passerelle du lab et ping la passerelle; cela ne valide pas profil WLAN ou pilote Windows.

**Dépannage et remise à zéro :** Si aucun bail n’existe, vérifier DHCP/VLAN ou configurer une IP statique de lab pour isoler L3; rétablir ensuite l’état VPCS initial.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
