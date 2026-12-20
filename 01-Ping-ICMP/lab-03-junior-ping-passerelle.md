# Lab 03 — Ping vers la passerelle et vers un autre réseau

<div align="center">
  <img src="https://img.shields.io/badge/LAB-03-2563EB?style=for-the-badge" alt="Lab 03">
  <img src="https://img.shields.io/badge/NIVEAU-JUNIOR-059669?style=for-the-badge" alt="Niveau junior">
  <img src="https://img.shields.io/badge/TH%C3%88ME-PASSERELLE%20%26%20ROUTAGE-7C3AED?style=for-the-badge" alt="Passerelle et routage">
</div>

**Niveau : Junior**

## Objectif

Relier deux réseaux avec un routeur, comprendre le rôle de la passerelle par défaut, et tester dans le bon ordre : soi-même, la passerelle, puis l'autre réseau.

## Topologie

```text
PC-A ──(Gi0/1)── SW-A ──(Gi0/0)── (Gi0/0) R1 (Gi0/1) ──(Gi0/0)── SW-B ──(Gi0/1)── PC-B
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 | `192.0.2.1/24` (LAN A) |
| R1 | Gi0/1 | `198.51.100.1/24` (LAN B) |
| PC-A | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-B | e0 | `198.51.100.10/24`, passerelle `198.51.100.1` |

## Prérequis

[Lab 01](lab-01-junior-premier-ping.md).

## Configuration

### SW-A

```text
enable
configure terminal
hostname SW-A
interface range GigabitEthernet0/0 - 1
 switchport mode access
 no shutdown
exit
interface GigabitEthernet0/1
 spanning-tree portfast
end
write memory
```

### SW-B

```text
enable
configure terminal
hostname SW-B
interface range GigabitEthernet0/0 - 1
 switchport mode access
 no shutdown
exit
interface GigabitEthernet0/1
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
 description LAN-A
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
interface GigabitEthernet0/1
 description LAN-B
 ip address 198.51.100.1 255.255.255.0
 no shutdown
end
write memory
```

### PC-A et PC-B

```text
PC-A> ip 192.0.2.10/24 192.0.2.1
PC-A> save
PC-B> ip 198.51.100.10/24 198.51.100.1
PC-B> save
```

## Vérification

Teste toujours dans cet ordre, de près en loin :

1. `PC-A> ping 192.0.2.1 -c 3` : la passerelle répond.
2. `PC-A> ping 198.51.100.1 -c 3` : l'autre interface de R1 répond.
3. `PC-A> ping 198.51.100.10 -c 3` : PC-B répond. Le paquet est passé par R1.
4. `PC-A> trace 198.51.100.10` : deux sauts, `192.0.2.1` puis `198.51.100.10`.
5. Sur R1 : `show ip route connected` : les deux réseaux directement connectés (`C`).

### Voir le rôle de la passerelle

Sur PC-A, retire-la : `ip 192.0.2.10/24`.

- `ping 192.0.2.1` répond toujours (même réseau).
- `ping 198.51.100.10` échoue : PC-A ne sait plus où envoyer le trafic destiné à un autre réseau.

Remets-la : `ip 192.0.2.10/24 192.0.2.1`.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le ping vers la passerelle échoue | `show ip interface brief` sur R1 : Gi0/0 doit être `up up`. L'adresse du PC est-elle dans `192.0.2.0/24` ? |
| Le ping vers la passerelle marche, pas celui vers l'autre réseau | Passerelle du PC (`show ip`) puis passerelle de PC-B. |

**Suite : [lab 04](lab-04-intermediaire-ping-etendu-traceroute.md).**
