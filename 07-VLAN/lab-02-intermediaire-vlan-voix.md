# Lab 02 — VLAN voix : un port, deux VLAN

<div align="center">
  <img src="https://img.shields.io/badge/LAB-02-2563EB?style=for-the-badge" alt="Lab 02">
  <img src="https://img.shields.io/badge/NIVEAU-INTERM%C3%89DIAIRE-D97706?style=for-the-badge" alt="Niveau intermédiaire">
  <img src="https://img.shields.io/badge/DOMAINE-VLAN-7C3AED?style=for-the-badge" alt="Domaine vlan">
</div>

**Niveau : Intermédiaire**

## Objectif

Configurer un port d'accès qui sert un PC (VLAN de données) et un téléphone IP (VLAN voix), sur deux switches reliés par un trunk, et vérifier le résultat.

## Scénario professionnel

Vous êtes administrateur réseau dans une entreprise déployant la téléphonie IP sur deux étages (SW1 et SW2). Chaque bureau doit héberger un PC (`192.0.2.0/24`) et un téléphone IP (`198.51.100.0/24`) sur un seul port mural. Vous devez configurer le VLAN voix 150 et valider le transit sur le trunk avec TEL-TEST et SRV-VOIX.

Votre mission consiste à :

1. Créer les VLAN 10 (`BUREAU`) et 150 (`VOIX`) sur SW1 et SW2.
2. Configurer le trunk `e0/0` entre les deux switches pour les VLAN 10 et 150.
3. Activer le VLAN voix 150 sur les ports `e0/1` (SW1) et `e0/2` (SW2).
4. Valider les pings intra-VLAN et vérifier l'isolation entre données et voix.

## Topologie

```text
PC-1 ──(e0/1)┐                              ┌(e0/1)── SRV-VOIX
              SW1 ──(e0/0)──── (e0/0) SW2  │
TEL-TEST (e0/2)┘                            └(e0/2)── PC-2
```

| Équipement | Adresse | VLAN |
|---|---|---|
| PC-1 | `192.0.2.10/24` | données 10 BUREAU (+ voix 150 sur le port) |
| PC-2 | `192.0.2.11/24` | données 10 BUREAU (+ voix 150 sur le port) |
| TEL-TEST | `198.51.100.10/24` | voix 150 |
| SRV-VOIX | `198.51.100.20/24` | voix 150 |

TEL-TEST représente un téléphone qui envoie son trafic dans le VLAN voix. Un vrai téléphone IP n'existe pas dans GNS3 : sur les ports PC-1 et PC-2, on vérifie la configuration.

## Prérequis

[Lab 01](lab-01-junior-creer-vlan.md) et [Trunk, lab 01](../08-Trunk/lab-01-junior-trunk-802-1q.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
vlan 10
 name BUREAU
vlan 150
 name VOIX
exit
interface Ethernet0/0
 description TRUNK-VERS-SW2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,150
 no shutdown
exit
interface Ethernet0/1
 description POSTE-A (PC + telephone)
 switchport mode access
 switchport access vlan 10
 switchport voice vlan 150
 spanning-tree portfast
 no shutdown
exit
interface Ethernet0/2
 description TEL-TEST
 switchport mode access
 switchport access vlan 150
 spanning-tree portfast
 no shutdown
end
write memory
```

**Explication :**

- `switchport trunk encapsulation dot1q` : force l'encapsulation 802.1Q avant de passer `Ethernet0/0` en trunk.
- `switchport mode trunk` : configure le lien inter-switches pour transporter plusieurs VLAN.
- `switchport trunk allowed vlan 10,150` : autorise uniquement les VLAN `10` (données) et `150` (voix) sur le trunk.
- `switchport access vlan 10` : définit le VLAN de données non étiqueté utilisé par PC-1 sur `Ethernet0/1`.
- `switchport voice vlan 150` : déclare le VLAN voix étiqueté destiné au téléphone IP sur le même port.

### SW2

```text
enable
configure terminal
hostname SW2
vlan 10
 name BUREAU
vlan 150
 name VOIX
exit
interface Ethernet0/0
 description TRUNK-VERS-SW1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,150
 no shutdown
exit
interface Ethernet0/1
 description SRV-VOIX
 switchport mode access
 switchport access vlan 150
 spanning-tree portfast
 no shutdown
exit
interface Ethernet0/2
 description POSTE-B (PC + telephone)
 switchport mode access
 switchport access vlan 10
 switchport voice vlan 150
 spanning-tree portfast
 no shutdown
end
write memory
```

Si ton image refuse `switchport trunk encapsulation dot1q`, ignore l'erreur et continue.

### PC

```text
PC-1> ip 192.0.2.10/24
PC-2> ip 192.0.2.11/24
TEL-TEST> ip 198.51.100.10/24
SRV-VOIX> ip 198.51.100.20/24
```

## Vérification

1. Sur SW1 : `show interfaces Ethernet0/1 switchport`. Cherche `Access Mode VLAN: 10 (BUREAU)` et `Voice VLAN: 150 (VOIX)`.
2. Sur SW1 : `show interfaces trunk`. Les VLAN 10 et 150 sont autorisés et actifs sur `e0/0`.
3. `PC-1> ping 192.0.2.11 -c 2` : succès à travers le trunk (VLAN 10).
4. `TEL-TEST> ping 198.51.100.20 -c 2` : succès à travers le trunk (VLAN 150).
5. `PC-1> ping 198.51.100.20 -c 2` : échec. Données et voix sont deux réseaux séparés, sans routeur entre eux.
6. Sur SW1 : `show vlan brief`. `e0/1` est listé dans le VLAN 10 (le VLAN voix est géré à part et n'apparaît pas à cet endroit).

## À retenir

Le téléphone apprend son VLAN voix grâce au protocole de découverte (CDP ou LLDP-MED), envoie ses trames **étiquetées** 150, et laisse passer celles du PC **non étiquetées** dans le VLAN 10.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le ping voix échoue | `show interfaces trunk` : le VLAN 150 est-il autorisé des deux côtés ? Existe-t-il sur les deux switches ? |
| `Voice VLAN` indique `none` | La commande `switchport voice vlan 150` est-elle sur le bon port ? |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Créer les VLAN 10 (`BUREAU`) et 150 (`VOIX`) sur SW1 et SW2.
- [ ] Configurer le trunk 802.1Q sur `Ethernet0/0` en autorisant les VLAN 10 et 150 des deux côtés.
- [ ] Associer le VLAN de données 10 et le VLAN voix 150 sur `Ethernet0/1` (SW1) et `Ethernet0/2` (SW2).
- [ ] Vérifier `Access Mode VLAN` et `Voice VLAN` avec `show interfaces Ethernet0/1 switchport`.
- [ ] Valider que PC-1 joint PC-2 et TEL-TEST joint SRV-VOIX, sans communication entre `192.0.2.0/24` et `198.51.100.0/24`.

**Résultat attendu :** les flux données (VLAN 10) et voix (VLAN 150) transitent de façon isolée sur le trunk et sont correctement associés sur les ports utilisateurs.

**Suite : [lab 03](lab-03-avance-depannage-vlan.md).**
