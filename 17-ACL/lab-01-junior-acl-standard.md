# Lab 01 — ACL standard

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ACL-7C3AED?style=for-the-badge" alt="Domaine acl">
</div>

**Niveau : Junior**

## Objectif

Bloquer un seul PC (PC-2) pour qu'il n'atteigne plus le réseau des serveurs, sans toucher aux autres. Une ACL standard filtre uniquement sur l'adresse **source**, donc on la place près de la **destination**.

## Scénario professionnel

Vous êtes technicien réseau dans une entreprise dont le routeur R1 sépare le réseau utilisateurs LAN A (`192.0.2.0/24`) du réseau serveurs LAN B (`198.51.100.0/24`).

Suite à une demande du responsable sécurité, le poste PC-2 (`192.0.2.11`) ne doit plus accéder au réseau des serveurs, tandis que PC-1 et R2 doivent conserver un accès normal. PC-2 doit toutefois continuer à joindre sa passerelle locale.

Votre mission consiste à :

1. Configurer l'adressage IP et les équipements de base sur SW-1, SW-2, R1, R2 et R3.
2. Créer une ACL standard filtrant uniquement PC-2 tout en autorisant le reste du trafic.
3. Appliquer cette ACL sur l'interface la plus proche de la destination sur R1.
4. Vérifier le blocage de PC-2 vers LAN B, le maintien des autres accès et les compteurs de l'ACL.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[Routage statique, lab 02](../13-Routage-statique/lab-02-junior-routes-statiques-3-routeurs.md).

## Configuration

### SW-1

```text
enable
configure terminal
hostname SW-1
interface range Ethernet0/0 - 3
 switchport mode access
 no shutdown
exit
interface range Ethernet0/1 - 3
 spanning-tree portfast
end
write memory
```

**Explication :**

- `switchport mode access` : place les ports utilisés en mode accès pour les équipements finaux.
- `spanning-tree portfast` : fait passer immédiatement les ports reliés aux hôtes/routeurs en état de transfert (à ne pas activer vers un autre commutateur).

### SW-2

```text
enable
configure terminal
hostname SW-2
interface range Ethernet0/0 - 2
 switchport mode access
 no shutdown
exit
interface range Ethernet0/1 - 2
 spanning-tree portfast
end
write memory
```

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
access-list 10 remark BLOQUER-PC-2
access-list 10 deny host 192.0.2.11
access-list 10 permit any
interface GigabitEthernet1/0
 ip access-group 10 out
end
write memory
```

**Explication :**

- `access-list 10 remark BLOQUER-PC-2` : documente le rôle de l'ACL standard numéro `10` (plage `1–99`).
- `access-list 10 deny host 192.0.2.11` : refuse uniquement les paquets provenant de l'adresse source PC-2 (`192.0.2.11`).
- `access-list 10 permit any` : autorise toutes les autres sources afin d'éviter le refus implicite en fin d'ACL.
- `ip access-group 10 out` : applique l'ACL en sortie de `GigabitEthernet1/0`, au plus près de la destination (LAN B).

### R2 (client)

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 ip address 192.0.2.2 255.255.255.0
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 192.0.2.1
end
write memory
```

### R3 (serveur Telnet)

```text
enable
configure terminal
hostname R3
enable secret Lab-Enable-2026
interface FastEthernet0/0
 ip address 198.51.100.20 255.255.255.0
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 198.51.100.1
line vty 0 4
 password Lab-Vty-2026
 login
end
write memory
```

### PC et serveur

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
PC-2> ip 192.0.2.11/24 192.0.2.1
SRV> ip 198.51.100.10/24 198.51.100.1
```

## Vérification

1. `PC-1> ping 198.51.100.10 -c 2` : succès.
2. `PC-2> ping 198.51.100.10 -c 2` : **échec**. VPCS affiche un message du type « administratively filtered » : R1 refuse le paquet à la sortie vers LAN B.
3. `PC-2> ping 192.0.2.1 -c 2` : succès. L'ACL n'est pas sur l'interface de LAN A : PC-2 joint toujours son routeur.
4. Sur R2 : `ping 198.51.100.10` : succès.
5. Sur R1 : `show access-lists`. Chaque ligne a un compteur : `deny host 192.0.2.11 (… matches)` et `permit any (… matches)`.
6. Sur R1 : `show ip interface GigabitEthernet1/0 | include access list`. `Outgoing access list is 10`.

## À retenir

- Standard (numéros 1-99 et 1300-1999) : filtre sur la source seulement. À placer **près de la destination**, sinon on bloque aussi ce qu'on ne voulait pas bloquer.
- Sans le `permit any`, tout serait refusé : l'ACL se termine par un refus implicite.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| PC-2 passe encore | L'ACL est-elle appliquée : `show ip interface g1/0` ? Dans le bon sens (`out`) ? |
| Plus personne ne passe | Le `permit any` est-il présent ? |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Configurer les interfaces de R1, R2, R3, SW-1, SW-2 ainsi que PC-1, PC-2 et SRV.
- [ ] Créer l'ACL standard `10` bloquant uniquement `host 192.0.2.11` et autorisant le reste avec `permit any`.
- [ ] Appliquer `ip access-group 10 out` sur `GigabitEthernet1/0` de R1 (près de la destination).
- [ ] Vérifier que PC-2 est bloqué vers `198.51.100.10` mais joint toujours sa passerelle `192.0.2.1`.
- [ ] Confirmer que PC-1 et R2 joignent `198.51.100.10` et observer les compteurs dans `show access-lists`.

**Résultat attendu :** seul PC-2 est empêché d'atteindre le réseau des serveurs LAN B, sans bloquer son accès à la passerelle ni affecter les autres postes.

**Suite : [lab 02](lab-02-intermediaire-acl-etendue.md).**
