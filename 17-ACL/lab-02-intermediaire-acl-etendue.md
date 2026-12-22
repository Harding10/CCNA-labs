# Lab 02 — ACL étendue : bloquer Telnet, laisser le ping

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ACL-7C3AED?style=for-the-badge" alt="Domaine acl">
</div>

**Niveau : Intermédiaire**

## Objectif

Filtrer selon la source, la destination, le protocole **et** le port : interdire Telnet (TCP 23) de LAN A vers R3, tout en laissant le ping et le reste du trafic. Une ACL étendue se place près de la **source**.

## Scénario professionnel

Vous êtes administrateur réseau dans une entreprise où le LAN A (`192.0.2.0/24`) accède aux services hébergés sur le LAN B (`198.51.100.0/24`) via le routeur R1.

Lors d'un audit interne, l'équipe constate que les équipements du LAN A peuvent ouvrir des sessions Telnet non chiffrées vers le routeur serveur R3 (`198.51.100.20`). La direction exige le blocage de ce service sans perturber les tests ICMP ni l'accès au serveur SRV (`198.51.100.10`).

Votre mission consiste à :

1. Constater que Telnet depuis R2 vers R3 et les pings depuis PC-1 fonctionnent initialement.
2. Créer sur R1 une ACL étendue nommée interdisant uniquement le flux TCP port 23 de LAN A vers R3.
3. Appliquer cette ACL au plus près de la source sur R1.
4. Vérifier le blocage de Telnet, le maintien des pings et l'incrémentation des compteurs.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[Lab 01](lab-01-junior-acl-standard.md). Reprends la configuration de SW-1, SW-2, R2, R3 et des PC du lab 01. Pour R1, remplace l'ACL par celle ci-dessous.

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 description LAN-A
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet1/0
 description LAN-B
 ip address 198.51.100.1 255.255.255.0
 no shutdown
exit
end
write memory
```

## Manipulation

### Avant l'ACL

1. Sur R2 : `telnet 198.51.100.20`. La connexion s'ouvre : `Password:`. Tape `Lab-Vty-2026`, puis `exit`.
2. `PC-1> ping 198.51.100.10 -c 2` : succès.

### Poser l'ACL

Sur R1 :

```text
configure terminal
ip access-list extended LAN-A-VERS-B
 remark Refuser Telnet vers R3
 deny tcp 192.0.2.0 0.0.0.255 host 198.51.100.20 eq 23
 remark Autoriser tout le reste
 permit ip any any
exit
interface FastEthernet0/0
 ip access-group LAN-A-VERS-B in
end
write memory
```

**Explication :**

- `ip access-list extended LAN-A-VERS-B` : crée une ACL étendue nommée filtrant source, destination, protocole et port.
- `deny tcp 192.0.2.0 0.0.0.255 host 198.51.100.20 eq 23` : bloque uniquement le trafic TCP destiné au port 23 (Telnet) de R3 depuis LAN A (`0.0.0.255` est le masque inversé de `/24`).
- `permit ip any any` : autorise tout autre trafic IP afin d'éviter le refus implicite en fin d'ACL.
- `ip access-group LAN-A-VERS-B in` : applique l'ACL en entrée de `FastEthernet0/0`, au plus près de la source.

Lecture de la ligne `deny` : **protocole** `tcp`, **source** `192.0.2.0 0.0.0.255` (tout LAN A), **destination** `host 198.51.100.20` (R3), **port destination** `eq 23` (Telnet).

## Vérification

1. Sur R2 : `telnet 198.51.100.20` : **échec**, `Destination unreachable; gateway or host down` ou un délai dépassé.
2. `PC-1> ping 198.51.100.20 -c 2` : succès. Le ping est de l'ICMP, pas du TCP 23.
3. `PC-1> ping 198.51.100.10 -c 2` : succès.
4. Sur R1 : `show access-lists LAN-A-VERS-B`. Le compteur de la ligne `deny tcp` a augmenté après ton essai Telnet.
5. Sur R1 : `show ip interface FastEthernet0/0 | include access list`. `Inbound access list is LAN-A-VERS-B`.

## À retenir

- Étendue (100-199, 2000-2699 ou nommée) : source, destination, protocole, port.
- Placement : **près de la source**, pour ne pas faire traverser le réseau à du trafic qui sera refusé.
- Sans `permit ip any any`, le refus implicite bloquerait aussi le ping, le DNS, tout.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Telnet passe encore | L'ACL est-elle bien appliquée en `in` sur `f0/0` ? Le compteur de `deny` bouge-t-il ? |
| Tout est bloqué | La ligne `permit ip any any` est-elle présente après le `deny` ? |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Vérifier que Telnet vers R3 (`198.51.100.20`) et les pings vers SRV réussissent avant la pose de l'ACL.
- [ ] Créer une ACL étendue nommée `LAN-A-VERS-B` bloquant uniquement `tcp` vers `198.51.100.20 eq 23` depuis `192.0.2.0/24`.
- [ ] Appliquer l'ACL en entrée (`in`) sur `FastEthernet0/0` de R1 et confirmer avec `show ip interface FastEthernet0/0 | include access list`.
- [ ] Confirmer que Telnet depuis R2 échoue tandis que les pings de PC-1 vers `198.51.100.10` et `198.51.100.20` réussissent.
- [ ] Vérifier l'incrémentation du compteur de la ligne `deny tcp` avec `show access-lists LAN-A-VERS-B`.

**Résultat attendu :** seul le trafic Telnet (TCP 23) du LAN A vers R3 est bloqué au plus près de la source, sans perturber les autres flux IP.

**Suite : [lab 03](lab-03-intermediaire-acl-nommees-ordre.md).**
