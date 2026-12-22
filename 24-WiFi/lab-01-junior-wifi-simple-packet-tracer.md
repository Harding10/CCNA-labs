# Lab 01 — Un réseau Wi-Fi simple (Packet Tracer)

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-WIFI-7C3AED?style=for-the-badge" alt="Domaine wifi">
</div>

**Niveau : Junior**

## Objectif

Créer un réseau sans fil sécurisé en WPA2 : un point d'accès, deux portables qui s'y connectent, et un routeur qui leur distribue une adresse.

## Scénario professionnel

Vous êtes technicien réseau junior chargé d'équiper une petite salle de réunion en accès Wi-Fi pour les collaborateurs. Deux postes portables (`Laptop-A` et `Laptop-B`) doivent s'associer de façon sécurisée au réseau `192.0.2.0/24` sans configuration IP manuelle.

Votre mission consiste à :

1. Configurer le routeur R1 en passerelle et serveur DHCP pour le réseau `192.0.2.0/24`.
2. Préparer les ports d'accès du commutateur SW1 pour relier R1 et le point d'accès AP1.
3. Paramétrer le SSID `LAB-WIFI` avec une sécurité WPA2-PSK (AES) sur AP1 et sur les portables.
4. Vérifier l'obtention des baux DHCP, la connectivité et le rejet d'un mot de passe erroné.

## Outil

Cisco Packet Tracer. Ce lab n'est pas faisable dans GNS3 (pas de radio).

## Topologie

```text
Laptop-A ·····(Wi-Fi)·····┐
                          AP1 ──(câble)── SW1 ──(câble)── R1
Laptop-B ·····(Wi-Fi)·····┘
```

| Équipement (Packet Tracer) | Modèle | Adresse |
|---|---|---|
| AP1 | Access Point-PT | Pas d'adresse nécessaire |
| SW1 | Switch 2960 | |
| R1 | Routeur 2911 (ou 1941) | `192.0.2.1/24`, serveur DHCP |
| Laptop-A, Laptop-B | Laptop-PT (carte sans fil intégrée) | DHCP |

Le réseau Wi-Fi : SSID `LAB-WIFI`, sécurité WPA2-PSK / AES, mot de passe `Lab-Wifi-2026`.

## Prérequis

[DHCP, lab 01](../05-DHCP/lab-01-junior-dhcp-simple.md).

## Configuration

### R1 (en ligne de commande)

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp pool WIFI
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
end
write memory
```

**Explication :**

- `ip dhcp excluded-address 192.0.2.1 192.0.2.99` : réserve les adresses `.1` à `.99` pour éviter leur attribution aux clients Wi-Fi.
- `ip dhcp pool WIFI` : crée l'étendue DHCP destinée aux postes sans fil.
- `network 192.0.2.0 255.255.255.0` : définit le sous-réseau distribué par le pool.
- `default-router 192.0.2.1` : transmet l'adresse de R1 comme passerelle par défaut.

### SW1

```text
enable
configure terminal
hostname SW1
interface range FastEthernet0/1 - 2
 switchport mode access
 no shutdown
end
write memory
```

**Explication :**

- `interface range FastEthernet0/1 - 2` : applique la même configuration aux ports reliant R1 et AP1.
- `switchport mode access` : place les deux ports en mode d'accès sur le VLAN par défaut.

Relie `R1 g0/0` à `SW1 f0/1`, et `AP1 Port 0` à `SW1 f0/2`.

### Le point d'accès (interface graphique)

Clique sur AP1, onglet **Config**, puis **Port 1** (la radio) :

1. **SSID** : `LAB-WIFI`
2. **Authentication** : `WPA2-PSK`
3. **PSK Pass Phrase** : `Lab-Wifi-2026`
4. **Encryption Type** : `AES`

### Les portables (interface graphique)

Pour chaque portable, onglet **Config**, **Wireless0** :

1. **SSID** : `LAB-WIFI`
2. **Authentication** : `WPA2-PSK`, **PSK Pass Phrase** : `Lab-Wifi-2026`, **Encryption** : `AES`
3. **IP Configuration** : `DHCP`

Si le portable est un modèle sans carte sans fil, éteins-le, remplace sa carte réseau filaire par le module sans fil `WPC300N`, rallume-le.

## Vérification

1. Dans Packet Tracer, un trait en pointillé relie chaque portable à l'AP : l'association a réussi.
2. Portable, **Command Prompt** : `ipconfig`. Adresse `192.0.2.100` ou voisine, passerelle `192.0.2.1`.
3. `ping 192.0.2.1` : succès. `ping <adresse de l'autre portable>` : succès.
4. Sur R1 : `show ip dhcp binding` : deux baux.
5. **Test de sécurité.** Change le mot de passe sur Laptop-B (`mauvais-mdp`) : l'association échoue, le trait pointillé disparaît, et `ipconfig` n'obtient pas d'adresse.

## À retenir

- Le point d'accès fait le pont entre la radio et le câble : il n'a pas besoin d'adresse IP pour transmettre.
- Un SSID ouvert (sans mot de passe) laisse n'importe qui se connecter. WPA2 ou WPA3 est la base.
- L'adresse IP vient de DHCP, comme sur un réseau filaire.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Aucun trait pointillé | SSID identique (majuscules), même sécurité des deux côtés ? |
| Associé mais pas d'adresse | Pool DHCP de R1, liaison `AP1`–`SW1`–`R1`. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Configurer la passerelle `192.0.2.1/24` et le pool DHCP `WIFI` sur R1 en excluant `.1` à `.99`.
- [ ] Préparer les ports d'accès `FastEthernet0/1 - 2` sur SW1 pour relier R1 et AP1.
- [ ] Paramétrer le SSID `LAB-WIFI` en `WPA2-PSK` / `AES` (`Lab-Wifi-2026`) sur AP1 et les deux portables.
- [ ] Vérifier l'attribution des baux DHCP (`ipconfig` et `show ip dhcp binding`) ainsi que la connectivité entre `Laptop-A`, `Laptop-B` et R1.
- [ ] Confirmer qu'un mot de passe erroné sur `Laptop-B` empêche l'association Wi-Fi et l'obtention d'une adresse IP.

**Résultat attendu :** être capable de déployer un réseau Wi-Fi simple sécurisé en WPA2-PSK avec attribution DHCP automatique sous Packet Tracer.

**Suite : [lab 02](lab-02-intermediaire-ssid-par-vlan.md).**
