# Lab 02 — QoS : classer et marquer le trafic

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

**Niveau : Intermédiaire**

## Objectif

Reconnaître un type de trafic sur un routeur (classification), lui apposer une marque de priorité (marquage DSCP), et prouver que la marque est bien arrivée de l'autre côté, avec les compteurs et avec Wireshark.

## Scénario professionnel

Vous êtes administrateur réseau et la liaison WAN `10.0.12.0/30` reliant R1 à R2 risque la congestion lors des heures de pointe. Pour préparer une future politique de priorisation, votre équipe souhaite d'abord classifier un flux test depuis PC-1 (`192.0.2.10`) vers `203.0.113.1`, le marquer en DSCP `af21`, et confirmer sa conservation à l'arrivée sur R2.

Votre mission consiste à :

1. Configurer le routage de base entre PC-1, R1 et R2 ainsi que la boucle `Loopback0` sur R2.
2. Créer sur R1 l'ACL `TRAFIC-ICMP`, la `class-map` et la `policy-map MARQUAGE` en sortie sur `g1/0`.
3. Mettre en place sur R2 la `policy-map COMPTE` en entrée sur `f0/0` pour compter les paquets marqués `af21`.
4. Valider le marquage par les compteurs `show policy-map interface` et par une capture Wireshark sur le lien R1–R2.

## Topologie

```text
PC-1 ──(f0/0)── R1 ──(g1/0)────(f0/0)── R2 ── Loopback0
```

| Équipement | Interface | Adresse |
|---|---|---|
| PC-1 | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| R1 | f0/0 | `192.0.2.1/24` |
| R1 | g1/0 | `10.0.12.1/30` |
| R2 | f0/0 | `10.0.12.2/30` |
| R2 | Loopback0 | `203.0.113.1/24` |

## Prérequis

[Routage statique, lab 03](../13-Routage-statique/lab-03-intermediaire-route-par-defaut.md) et [ACL, lab 02](../17-ACL/lab-02-intermediaire-acl-etendue.md).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet1/0
 ip address 10.0.12.1 255.255.255.252
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 10.0.12.2
ip access-list extended TRAFIC-ICMP
 permit icmp any any
exit
class-map match-all CLASSE-ICMP
 match access-group name TRAFIC-ICMP
exit
policy-map MARQUAGE
 class CLASSE-ICMP
  set dscp af21
 class class-default
  set dscp default
exit
interface GigabitEthernet1/0
 service-policy output MARQUAGE
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 ip address 10.0.12.2 255.255.255.252
 no shutdown
exit
interface Loopback0
 ip address 203.0.113.1 255.255.255.0
exit
ip route 192.0.2.0 255.255.255.0 10.0.12.1
class-map match-all RECU-AF21
 match dscp af21
exit
policy-map COMPTE
 class RECU-AF21
exit
interface FastEthernet0/0
 service-policy input COMPTE
end
write memory
```

### PC-1

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
```

## Les trois étapes

| Étape | Rôle | Dans ce lab |
|---|---|---|
| Classification | Reconnaître un trafic | `class-map` + ACL : tout l'ICMP |
| Marquage | Lui apposer une marque dans l'en-tête IP | `set dscp af21` |
| Politique | Dire quoi en faire (priorité, limite…) | Ici : le marquer et le compter |

## Vérification

1. `PC-1> ping 203.0.113.1 -c 10` : succès.
2. Sur R1 : `show policy-map interface GigabitEthernet1/0`. Sous `Service-policy output: MARQUAGE`, la classe `CLASSE-ICMP` indique des paquets correspondants (`packets` à 10 ou plus) et `QoS Set dscp af21`. La classe `class-default` compte le reste (protocoles de routage, etc.).
3. Sur R2 : `show policy-map interface FastEthernet0/0`. La classe `RECU-AF21` compte les paquets reçus portant la marque **af21** : la marque posée par R1 a bien traversé le lien.
4. **Preuve visuelle.** Dans GNS3, clic droit sur le lien `R1`–`R2`, **Start capture**. Relance le ping. Dans Wireshark, ouvre un paquet ICMP et déplie **Internet Protocol** : `Differentiated Services Field: 0x48 (DSCP: AF21)`.
5. Compare avec un paquet non marqué : `PC-1> ping 192.0.2.1` ne passe pas par le lien (il s'arrête sur R1). Pour du trafic non-ICMP, la valeur est `0x00` (`CS0`).

## Valeurs DSCP à connaître

| Classe | Valeur | Usage typique |
|---|---|---|
| `default` (CS0) | 0 | Trafic ordinaire |
| `af21` | 18 | Données importantes |
| `af41` | 34 | Vidéo |
| `ef` | 46 | Voix (priorité absolue) |

## À retenir

La QoS ne crée pas de bande passante : elle décide **qui passe en premier** quand le lien est saturé. Le marquage se fait le plus près possible de la source, puis les équipements suivants font confiance à la marque.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Compteurs à zéro sur R1 | La politique est-elle appliquée en `output` sur `g1/0` ? Le ping a-t-il été lancé après ? |
| Compteurs à zéro sur R2 | La marque `af21` est-elle présente (capture) ? `service-policy input COMPTE` est-il sur `f0/0` ? |
| `service-policy` refusée | Ton image ne gère pas le MQC sur cette interface virtuelle. |
