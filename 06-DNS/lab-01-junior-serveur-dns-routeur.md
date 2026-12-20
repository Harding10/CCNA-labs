# Lab 01 — Un routeur comme serveur DNS

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-DNS-7C3AED?style=for-the-badge" alt="Domaine dns">
</div>

**Niveau : Junior**

## Objectif

Configurer R1 pour répondre aux questions DNS, et vérifier que des PC trouvent un serveur par son nom.

## Topologie

```text
PC-A ──(Gi0/1)── SW1 ──(Gi0/0)── (Gi0/0) R1
SRV  ──(Gi0/2)──┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `192.0.2.1/24` (serveur DNS) |
| SRV | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-A | e0 | `192.0.2.20/24`, passerelle `192.0.2.1` |

Noms enregistrés : `srv.lab.test` et `www.lab.test` pointent tous deux vers `192.0.2.10`.

## Prérequis

[Ping-ICMP, lab 03](../01-Ping-ICMP/lab-03-junior-ping-passerelle.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface GigabitEthernet0/0
 description VERS-R1
 switchport mode access
 no shutdown
exit
interface range GigabitEthernet0/1 - 2
 description HOTE
 switchport mode access
 spanning-tree portfast
 no shutdown
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
ip domain-name lab.test
interface GigabitEthernet0/0
 description LAN
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
ip dns server
ip host srv.lab.test 192.0.2.10
ip host www.lab.test 192.0.2.10
end
write memory
```

### SRV et PC-A

```text
SRV> ip 192.0.2.10/24 192.0.2.1
SRV> save
PC-A> ip 192.0.2.20/24 192.0.2.1
PC-A> ip dns 192.0.2.1
PC-A> save
```

## Vérification

1. `PC-A> ping 192.0.2.10 -c 2` : le réseau fonctionne, avant même le DNS.
2. `PC-A> ping srv.lab.test -c 2` : le PC affiche l'adresse résolue (`192.0.2.10`), puis les réponses.
3. `PC-A> ping www.lab.test -c 2` : même adresse, un autre nom.
4. `PC-A> ping absent.lab.test -c 2` : la résolution échoue (nom inconnu de R1).
5. Sur R1 : `show hosts` liste les noms configurés.
6. Sur R1 : `show running-config | include ip dns` affiche `ip dns server`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le ping par adresse marche, pas par nom | `show ip` sur PC-A : le DNS est-il `192.0.2.1` ? `ip dns server` est-il dans la configuration de R1 ? |
| Un nom donne la mauvaise adresse | `show hosts` sur R1. |

**Suite : [lab 02](lab-02-junior-routeur-client-dns.md).**
