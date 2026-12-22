# Lab 01 — CDP : découvrir ses voisins

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-CDP-LLDP-7C3AED?style=for-the-badge" alt="Domaine cdp-lldp">
</div>

**Niveau : Junior**

## Objectif

Lire la table des voisins CDP d'un routeur et d'un switch, obtenir le détail d'un voisin, puis désactiver CDP où il ne doit pas fonctionner.

## Scénario professionnel

Vous êtes technicien réseau chargé de mettre à jour la documentation physique d'un local technique reliant le routeur R1 et les commutateurs SW1 et SW2 sur le réseau `192.0.2.0/24`. Avant d'ouvrir une interconnexion vers un réseau externe, votre responsable vous demande également de limiter les informations techniques exposées par les équipements Cisco.

Votre mission consiste à :

1. Consulter les voisins directs détectés par CDP sur SW1 et R1 et relever leurs informations détaillées.
2. Vérifier l'activation du protocole et les compteurs de trafic sur les interfaces.
3. Constater la limite de portée de CDP entre R1 et SW2.
4. Désactiver CDP sur un port précis puis de manière globale avant de le réactiver.

## Topologie

```text
R1 ──(f0/0)────(e0/0)── SW1 ──(e0/1)────(e0/0)── SW2
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` |
| SW1 | Vlan1 | `192.0.2.11/24` |
| SW2 | Vlan1 | `192.0.2.12/24` |

## Prérequis

[Switch de base, lab 01](../03-Switch-de-base/lab-01-junior-configuration-switch.md).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
write memory
```

### SW1

```text
enable
configure terminal
hostname SW1
interface range Ethernet0/0 - 1
 switchport mode access
 no shutdown
exit
interface Vlan1
 ip address 192.0.2.11 255.255.255.0
 no shutdown
end
write memory
```

**Explication :**

- `interface range Ethernet0/0 - 1` : sélectionne simultanément les ports reliés à R1 et SW2.
- `switchport mode access` : fixe ces ports en mode accès pour le trafic utilisateur/local.
- `interface Vlan1` : attribue l'adresse IP de gestion `192.0.2.11/24` que CDP pourra annoncer à ses voisins.

### SW2

```text
enable
configure terminal
hostname SW2
interface Ethernet0/0
 switchport mode access
 no shutdown
exit
interface Vlan1
 ip address 192.0.2.12 255.255.255.0
 no shutdown
end
write memory
```

CDP est actif par défaut : il n'y a rien à activer.

## Vérification

1. Sur SW1 : `show cdp neighbors`. Deux lignes : `R1` vu par `e0/0`, `SW2` vu par `e0/1`. Colonnes utiles : `Local Intrfce` (ton port), `Port ID` (le port de l'autre côté), `Platform`.
2. Sur SW1 : `show cdp neighbors detail`. Pour chaque voisin : `Device ID`, `IP address`, `Platform`, version d'IOS, et les deux ports.
3. Sur R1 : `show cdp neighbors`. Un seul voisin direct : SW1. R1 ne voit pas SW2 : CDP ne dépasse jamais le voisin direct.
4. Sur R1 : `show cdp interface`. CDP est actif sur `f0/0`, avec ses minuteurs (envoi toutes les 60 s).
5. Sur SW1 : `show cdp traffic`. Les compteurs de paquets CDP envoyés et reçus.

### Désactiver CDP

Sur un lien vers un réseau extérieur, CDP n'a pas sa place (il révèle le modèle et la version d'IOS).

1. Sur SW1, désactive-le sur un port : `interface Ethernet0/1` puis `no cdp enable`. Sur SW1, `SW2` disparaît de `show cdp neighbors` après quelques minutes (ou immédiatement après `clear cdp table`).
2. Remets `cdp enable`.
3. Pour tout désactiver sur l'équipement : `no cdp run` (global), et `cdp run` pour le réactiver.

## À retenir

CDP fonctionne en couche 2 : pas besoin d'adresse IP pour voir ses voisins. Il ne voit que les voisins directs.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Table vide | Les interfaces sont-elles `up up` ? Attends une minute : CDP envoie toutes les 60 s. |
| Un voisin manque | `show cdp interface` : CDP est-il actif sur ce port ? `no cdp run` global ? |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Lire `show cdp neighbors` sur SW1 pour identifier R1 (`e0/0`) et SW2 (`e0/1`) avec `Local Intrfce`, `Port ID` et `Platform`.
- [ ] Relever l'adresse IP de gestion, la plateforme et la version d'IOS d'un voisin avec `show cdp neighbors detail`.
- [ ] Expliquer pourquoi R1 voit uniquement SW1 et ne découvre pas SW2 via CDP.
- [ ] Vérifier l'état et les compteurs CDP avec `show cdp interface` et `show cdp traffic`.
- [ ] Désactiver puis réactiver CDP sur `e0/1` (`no cdp enable` / `cdp enable`) et globalement (`no cdp run` / `cdp run`).

**Résultat attendu :** être capable d'inventorier les voisins Cisco directs via CDP et de contrôler son activation par interface ou globalement.

**Suite : [lab 02](lab-02-junior-lldp.md).**
