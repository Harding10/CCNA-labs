# Lab 02 — NTP : une heure commune

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SYSLOG-NTP-7C3AED?style=for-the-badge" alt="Domaine syslog-ntp">
</div>

**Niveau : Intermédiaire**

## Objectif

Faire de R1 un serveur d'heure et synchroniser R2 dessus, puis sécuriser l'échange avec une clé d'authentification.

## Scénario professionnel

Vous êtes administrateur réseau dans une entreprise dont les routeurs R1 et R2 présentent des horloges décalées. Sans heure commune, l'équipe a du mal à corréler les événements survenus sur la liaison `10.0.12.0/30` lors des audits et des analyses d'incidents.

Votre mission consiste à :

1. Configurer R1 comme référence NTP locale (strate 3) avec le fuseau horaire UTC.
2. Synchroniser R2 sur R1 via `ntp server 10.0.12.1` et vérifier la strate obtenue.
3. Contrôler l'état des associations et la source d'horloge avec les commandes de diagnostic NTP.
4. Sécuriser facultativement l'échange NTP par authentification MD5 afin d'éviter toute source non autorisée.

## Topologie

```text
R1 ──(f0/0)────(f0/0)── R2
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 (serveur NTP) | f0/0 | `10.0.12.1/30` |
| R2 (client NTP) | f0/0 | `10.0.12.2/30` |

## Prérequis

[Lab 01](lab-01-junior-syslog-local.md).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address 10.0.12.1 255.255.255.252
 no shutdown
exit
clock timezone UTC 0
ntp master 3
end
clock set 10:00:00 19 December 2026
write memory
```

**Explication :**

- `clock timezone UTC 0` : fixe le fuseau horaire de R1 sur UTC sans décalage.
- `ntp master 3` : déclare R1 comme source NTP locale de strate 3.
- `clock set 10:00:00 19 December 2026` : règle manuellement l'heure système en mode EXEC privilégié.

`ntp master 3` fait de R1 une source d'heure de niveau (strate) 3, à partir de sa propre horloge, sans serveur externe. `clock set` s'exécute en mode privilégié, pas en configuration.

### R2

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 ip address 10.0.12.2 255.255.255.252
 no shutdown
exit
clock timezone UTC 0
ntp server 10.0.12.1
end
write memory
```

**Explication :**

- `clock timezone UTC 0` : aligne le fuseau horaire de R2 sur celui de R1.
- `ntp server 10.0.12.1` : désigne R1 comme serveur NTP à interroger.

## Vérification

La synchronisation prend de 2 à 10 minutes : sois patient.

1. Sur R2 : `show ntp associations`. Une ligne `10.0.12.1`. Le symbole `*` devant (`*~10.0.12.1`) indique le serveur choisi ; `~` indique un serveur configuré.
2. Sur R2 : `show ntp status`. `Clock is synchronized, stratum 4, reference is 10.0.12.1`. R2 est un cran plus bas que R1 (3).
3. Sur R2 : `show clock detail`. L'heure est proche de celle de R1, avec la source `NTP`.
4. Sur R1 : `show ntp status` : `Clock is synchronized, stratum 3`, référence `127.127.1.1` (son horloge interne).

## Authentification (facultatif)

Sans elle, n'importe quel équipement peut se présenter comme serveur et décaler l'heure de R2. Sur **R1** :

```text
configure terminal
ntp authentication-key 1 md5 Lab-Ntp-2026
ntp trusted-key 1
end
```

**Explication :**

- `ntp authentication-key 1 md5 Lab-Ntp-2026` : définit la clé secrète MD5 numéro 1 partagée entre serveur et client.
- `ntp trusted-key 1` : autorise l'utilisation de la clé 1 comme clé de confiance NTP.

Sur **R2** :

```text
configure terminal
ntp authenticate
ntp authentication-key 1 md5 Lab-Ntp-2026
ntp trusted-key 1
no ntp server 10.0.12.1
ntp server 10.0.12.1 key 1
end
```

**Explication :**

- `ntp authenticate` : active l'exigence d'authentification pour les serveurs NTP.
- `no ntp server 10.0.12.1` : retire l'association NTP non authentifiée existante.
- `ntp server 10.0.12.1 key 1` : réassocie R1 en exigeant la clé d'authentification 1.

Attends quelques minutes : `show ntp associations detail` affiche `authenticated`. Pour voir l'effet, change la clé de R2 (`Autre-Cle-2026`) : la synchronisation tombe.

## À retenir

- L'**heure exacte** est ce qui rend les journaux comparables : un événement ne peut être relié à un autre que si leurs horloges concordent.
- Une **strate** indique la distance à la source de référence : plus le chiffre est bas, plus la source est proche d'une horloge de référence. Une strate 16 signifie « non synchronisé ».
- Ici, R1 sert de source à lui-même. Sur un vrai réseau, le serveur interne se synchronise sur des serveurs publics ou un récepteur GPS.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `Clock is unsynchronized` | Attends plusieurs minutes. `ping 10.0.12.1` depuis R2. |
| `show ntp associations` est vide | `ntp server 10.0.12.1` est-il configuré sur R2 ? |
| Strate 16 | R1 a-t-il bien `ntp master 3` ? |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Régler le fuseau horaire (`UTC 0`), l'heure et `ntp master 3` sur R1.
- [ ] Configurer `ntp server 10.0.12.1` sur R2 pour le synchroniser sur R1.
- [ ] Vérifier la synchronisation (`*` devant `10.0.12.1` et strate 4) avec `show ntp associations`, `show ntp status` et `show clock detail`.
- [ ] Activer l'authentification MD5 NTP avec la clé `1` (`Lab-Ntp-2026`) et vérifier `authenticated` dans `show ntp associations detail`.

**Résultat attendu :** être capable de synchroniser deux routeurs Cisco par NTP et de sécuriser leur association par authentification MD5.

**Suite : [lab 03](lab-03-intermediaire-syslog-central.md).**
