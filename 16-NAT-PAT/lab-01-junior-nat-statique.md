# Lab 01 — NAT statique

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-NAT-PAT-7C3AED?style=for-the-badge" alt="Domaine nat-pat">
</div>

**Niveau : Junior**

## Objectif

Associer une adresse privée à une adresse publique fixe, voir que le serveur « Internet » répond à l'adresse publique, et constater qu'un hôte privé non traduit ne peut pas sortir.

## Topologie

La maquette commune du [README](README.md). Seuls PC-A et PC-B servent ici.

| Équipement | Adresse |
|---|---|
| PC-A | `10.0.10.10/24`, passerelle `10.0.10.1` |
| PC-B | `10.0.10.11/24`, passerelle `10.0.10.1` |
| SRV | `198.51.100.10/24`, passerelle `198.51.100.1` |

Traduction voulue : `10.0.10.10` (privée) ↔ `203.0.113.10` (publique).

## Prérequis

[Routage statique, lab 03](../13-Routage-statique/lab-03-intermediaire-route-par-defaut.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface range GigabitEthernet0/0 - 3
 switchport mode access
 no shutdown
exit
interface range GigabitEthernet0/1 - 3
 spanning-tree portfast
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
interface GigabitEthernet0/0
 description INSIDE
 ip address 10.0.10.1 255.255.255.0
 ip nat inside
 no shutdown
exit
interface GigabitEthernet0/1
 description OUTSIDE
 ip address 203.0.113.2 255.255.255.0
 ip nat outside
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 203.0.113.1
ip nat inside source static 10.0.10.10 203.0.113.10
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
interface GigabitEthernet0/0
 ip address 203.0.113.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet0/1
 ip address 198.51.100.1 255.255.255.0
 no shutdown
end
write memory
```

### PC et serveur

```text
PC-A> ip 10.0.10.10/24 10.0.10.1
PC-B> ip 10.0.10.11/24 10.0.10.1
SRV> ip 198.51.100.10/24 198.51.100.1
```

## Vérification

1. `PC-A> ping 198.51.100.10 -c 3` : succès. Le serveur répond à une adresse publique.
2. Sur R1 : `show ip nat translations`. Une entrée statique : `Inside global 203.0.113.10`, `Inside local 10.0.10.10`. Pendant le ping, des lignes `icmp` s'y ajoutent.
3. Sur R1 : `show ip nat statistics`. Les interfaces `inside` et `outside`, le nombre de traductions et de paquets traduits (`Hits`).
4. `PC-B> ping 198.51.100.10 -c 3` : **échec**. PC-B n'a pas de traduction : sa source `10.0.10.11` quitte R1 telle quelle, et R2 ne sait pas y répondre.
5. Depuis l'extérieur : `SRV> ping 203.0.113.10 -c 3` : succès. Le trafic entre par l'adresse publique, R1 le traduit en `10.0.10.10` et le remet à PC-A. R1 répond lui-même aux demandes ARP pour `203.0.113.10`.

## À retenir

Le NAT statique est une correspondance fixe, dans les deux sens : c'est ce qui permet de publier un serveur interne. Les hôtes sans traduction ne sortent pas.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Aucune traduction | `ip nat inside` et `ip nat outside` sont-ils sur les **bonnes** interfaces ? `show ip nat statistics`. |
| Traduction créée mais pas de réponse | `ping 198.51.100.10` depuis R1 : la route par défaut vers R2 est-elle là ? |

**Suite : [lab 02](lab-02-intermediaire-nat-dynamique.md).**
