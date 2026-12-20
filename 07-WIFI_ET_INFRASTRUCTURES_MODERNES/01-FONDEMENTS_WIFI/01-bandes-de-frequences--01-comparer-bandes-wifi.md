**Niveau de difficulté : Junior**

# TP — Comparer les bandes Wi-Fi

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

> **Scénario :** Deux postes ont des mesures différentes à proximité et derrière des cloisons; choisir la bande selon le besoin.

## Objectifs

- Distinguer les usages des bandes 2,4 GHz et 5 GHz.
- Choisir une bande selon la portée, le débit attendu et les obstacles.
- Justifier une décision à partir de mesures de laboratoire.

## Prérequis

Connaître SSID, point d’accès (AP), RSSI et débit. Prévoir Packet Tracer, GNS3 avec équipements Wi-Fi simulés, ou un AP et deux clients dans un laboratoire isolé autorisé. Aucune émission radio n’est nécessaire : le scénario ci-dessous peut être simulé avec des valeurs fournies.

## Topologie et données

Un AP de laboratoire publie `ATELIER-24` en 2,4 GHz et `ATELIER-5` en 5 GHz. Deux clients sont placés à 3 m (salle ouverte) et 12 m (deux cloisons). Utiliser ce relevé fictif :

| Emplacement | Bande | RSSI | Débit utile observé |
|---|---:|---:|---:|
| 3 m, ouvert | 2,4 GHz | -48 dBm | 72 Mb/s |
| 3 m, ouvert | 5 GHz | -45 dBm | 240 Mb/s |
| 12 m, cloisons | 2,4 GHz | -64 dBm | 38 Mb/s |
| 12 m, cloisons | 5 GHz | -77 dBm | 12 Mb/s |

## Étapes

1. Dans le simulateur, créer l’AP et deux clients, ou annoter la topologie fournie. Nommer les deux SSID sans utiliser de données personnelles.
2. Associer le client proche successivement à chaque SSID et noter bande, RSSI et débit. En simulation, reporter la première moitié du tableau.
3. Répéter pour le client éloigné et les valeurs de la seconde moitié. Ne pas déplacer ni reconfigurer un réseau tiers.
4. Comparer les résultats : la fréquence la plus élevée ne signifie pas automatiquement une meilleure portée. Expliquer l’effet de l’atténuation et des obstacles.
5. Pour un poste fixe proche de l’AP, choisir la bande priorisant le débit; pour la zone éloignée, choisir celle dont la couverture reste exploitable.

## Vérification et résultats attendus

Le client proche obtient ici le meilleur débit en 5 GHz; le client éloigné conserve un RSSI et un débit plus utilisables en 2,4 GHz. Les valeurs sont indicatives, pas des seuils universels. Une conclusion correcte tient compte de l’environnement, de la capacité et des limites réglementaires locales.

## Livrable

Remettre un schéma, le tableau complété, puis une recommandation de bande pour chaque client justifiée en trois phrases.

## Atelier pratique GNS3 — Comparer des profils de bande sans radio simulée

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

**Manipulation :**

Les bandes ne sont pas simulées par les commandes suivantes : elles valident seulement deux segments Ethernet représentant des zones. Basculer PC2 sur VLAN20 et router les VLAN10/20; conserver les mesures radio du tableau comme données séparées.

```text
SW1(config)# vlan 20
SW1(config-vlan)# name ZONE-B
SW1(config)# interface gi0/1
SW1(config-if)# switchport access vlan 20
SW1(config)# interface gi0/2
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,20
R1(config)# interface g0/0
R1(config-if)# no ip address
R1(config)# interface g0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 192.0.2.1 255.255.255.0
R1(config)# interface g0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 198.51.100.1 255.255.255.0
PC1> ip 192.0.2.10/24 192.0.2.1
PC2> ip 198.51.100.20/24 198.51.100.1
```

**Vérification et résultat attendu :**

```text
SW1# show vlan brief
R1# show ip interface brief
PC1> ping 192.0.2.1
```

Le chemin filaire et la passerelle sont vérifiables dans GNS3; les conclusions radio s’appuient explicitement sur les mesures fournies, pas sur un RSSI GNS3.

**Dépannage et remise à zéro :** Si les valeurs divergent, vérifier d’abord le scénario de mesure et les obstacles; ne pas présenter le ping Ethernet comme une mesure de bande ou portée. Revenir aux VLAN/IP du plan initial.
Pour les ateliers qui conservent le LAN commun, vérifier le socle avec `SW1# show vlan brief`, `R1# show ip interface brief`, `PC1> show ip` et `PC1> ping 192.0.2.1`; une topologie de remplacement se valide avec les adresses et passerelles de son propre plan. Garder les modifications dans ce projet GNS3, jamais sur un réseau réel.
