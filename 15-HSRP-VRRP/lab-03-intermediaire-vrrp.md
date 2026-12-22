# Lab 03 — VRRP : le standard

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-HSRP-VRRP-7C3AED?style=for-the-badge" alt="Domaine hsrp-vrrp">
</div>

**Niveau : Intermédiaire**

## Objectif

Remplacer HSRP par VRRP sur la même maquette : même idée (une passerelle virtuelle partagée), mais avec un protocole standard, non propriétaire Cisco.

## Scénario professionnel

Vous êtes administrateur réseau dans une organisation qui prévoit d'introduire des routeurs d'un autre constructeur en redondance de passerelle sur le LAN `192.0.2.0/24`. Afin de préparer cette migration vers un standard ouvert de l'IETF, vous devez remplacer HSRP par VRRP entre R1 (`192.0.2.2`) et R2 (`192.0.2.3`) tout en maintenant la passerelle virtuelle `192.0.2.1` pour PC-1.

Votre mission consiste à :

1. Retirer la configuration HSRP existante sur `FastEthernet0/0` de R1 et R2.
2. Déployer le groupe VRRP `1` avec l'adresse virtuelle `192.0.2.1`, en attribuant la priorité `110` à R1 et la priorité par défaut (`100`) à R2.
3. Vérifier les rôles `Master` et `Backup` avec `show vrrp brief`, ainsi que l'adresse MAC virtuelle dans le cache ARP de PC-1.
4. Tester la bascule vers R2 puis le retour automatique de R1 lors de la coupure et du rétablissement de `FastEthernet0/0`.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[Lab 01](lab-01-intermediaire-hsrp.md). Reprends sa configuration complète (SW1, R1, R2, R3, PC-1).

## Configuration

Sur **R1** et **R2**, retire d'abord HSRP :

```text
configure terminal
interface FastEthernet0/0
 no standby 1 ip
 no standby 1 priority
 no standby 1 preempt
end
```

### R1 (maître)

```text
configure terminal
interface FastEthernet0/0
 vrrp 1 ip 192.0.2.1
 vrrp 1 priority 110
end
write memory
```

### R2 (secours)

```text
configure terminal
interface FastEthernet0/0
 vrrp 1 ip 192.0.2.1
end
write memory
```

R2 garde la priorité par défaut, `100`. Avec VRRP, la reprise du rôle de maître (`preempt`) est **activée par défaut**.

## Vérification

1. Sur R1 : `show vrrp brief`. Le groupe `1`, priorité `110`, état **`Master`**, adresse virtuelle `192.0.2.1`.
2. Sur R2 : `show vrrp brief` : état **`Backup`**.
3. `PC-1> ping 192.0.2.1 -c 2` et `PC-1> ping 203.0.113.1 -c 3` : succès.
4. `PC-1> arp` : l'entrée de `192.0.2.1` est la MAC virtuelle VRRP, de la forme `0000.5e00.0101` (`5e00.01` suivi du numéro de groupe en hexadécimal).
5. Lance `PC-1> ping 203.0.113.1 -t`. Sur R1 : `interface FastEthernet0/0` puis `shutdown`. R2 devient `Master` en quelques secondes. `no shutdown` : R1 reprend le rôle.

## HSRP et VRRP côte à côte

| | HSRP | VRRP |
|---|---|---|
| Origine | Cisco | IETF (standard) |
| Routeur principal | `Active` | `Master` |
| Routeur de secours | `Standby` | `Backup` |
| Reprise du rôle | À activer (`preempt`) | Active par défaut |
| MAC virtuelle | `0000.0c07.acXX` | `0000.5e00.01XX` |
| Commande de vérification | `show standby brief` | `show vrrp brief` |

## À retenir

Si ton réseau mélange des marques, utilise VRRP. Dans un réseau 100 % Cisco, HSRP est plus courant. Les deux répondent au même besoin.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Les deux routeurs sont `Master` | Même numéro de groupe et même adresse virtuelle ? |
| La commande `vrrp 1 ip` est inconnue | Ton image ne gère pas VRRP : reste sur le lab HSRP. |
| L'adresse virtuelle ne répond pas | HSRP a-t-il été retiré ? `show standby brief` doit être vide. |

**Suite : [lab 04](lab-04-avance-depannage-hsrp.md).**
