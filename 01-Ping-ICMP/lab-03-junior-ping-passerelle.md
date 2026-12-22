# Lab 03 — Ping vers la passerelle et vers un autre réseau

<div align="center">
  <img src="https://img.shields.io/badge/LAB-03-2563EB?style=for-the-badge" alt="Lab 03">
  <img src="https://img.shields.io/badge/NIVEAU-JUNIOR-059669?style=for-the-badge" alt="Niveau junior">
  <img src="https://img.shields.io/badge/TH%C3%88ME-PASSERELLE%20%26%20ROUTAGE-7C3AED?style=for-the-badge" alt="Passerelle et routage">
</div>

**Niveau : Junior**

## Objectif

Relier deux réseaux avec un routeur, comprendre le rôle de la passerelle par défaut, et tester dans le bon ordre : soi-même, la passerelle, puis l'autre réseau.

## Scénario professionnel

Vous êtes technicien réseau dans une PME qui sépare désormais deux équipes sur deux réseaux locaux distincts : le LAN A (`192.0.2.0/24`) et le LAN B (`198.51.100.0/24`), interconnectés par le routeur `R1`. Un poste de chaque service (`PC-1` et `PC-2`) doit pouvoir échanger avec l'autre en s'appuyant sur sa passerelle par défaut.

Votre mission consiste à :

1. Configurer les commutateurs `SW-1` et `SW-2`, les interfaces de `R1` et l'adressage IP des deux postes.
2. Valider la connectivité étape par étape, de la passerelle locale jusqu'au poste distant, puis tracer le chemin.
3. Vérifier les réseaux directement connectés sur `R1`.
4. Retirer puis rétablir temporairement la passerelle de `PC-1` pour démontrer son rôle.

## Topologie


![alt text](../image/01-Ping-ICMP/lab-03-junior-ping-passerelle/image.png)

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` (LAN A) |
| R1 | g1/0 | `198.51.100.1/24` (LAN B) |
| PC-1 | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-2 | e0 | `198.51.100.10/24`, passerelle `198.51.100.1` |

## Prérequis

[Lab 01](lab-01-junior-premier-ping.md).

## Configuration

### SW-1

```text
enable
configure terminal
hostname SW-1
interface range Ethernet0/0 - 1
 switchport mode access
 no shutdown
exit
interface Ethernet0/1
 spanning-tree portfast
end
write memory
```

### SW-2

```text
enable
configure terminal
hostname SW-2
interface range Ethernet0/0 - 1
 switchport mode access
 no shutdown
exit
interface Ethernet0/1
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
end
write memory
```

**Explication :**

- `ip address 192.0.2.1 255.255.255.0` : assigne la passerelle du LAN A sur `FastEthernet0/0`.
- `ip address 198.51.100.1 255.255.255.0` : assigne la passerelle du LAN B sur `GigabitEthernet1/0`.
- `description LAN-A` / `LAN-B` : identifie clairement le réseau raccordé à chaque interface de routage.

### PC-1 et PC-2

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
PC-1> save
PC-2> ip 198.51.100.10/24 198.51.100.1
PC-2> save
```

**Explication :**

- `ip <adresse>/<masque> <passerelle>` : configure à la fois l'adresse IP du poste et le routeur par défaut à utiliser pour les réseaux distants.

## Vérification

Teste toujours dans cet ordre, de près en loin :

1. `PC-1> ping 192.0.2.1 -c 3` : la passerelle répond.
2. `PC-1> ping 198.51.100.1 -c 3` : l'autre interface de R1 répond.
3. `PC-1> ping 198.51.100.10 -c 3` : PC-2 répond. Le paquet est passé par R1.
4. `PC-1> trace 198.51.100.10` : deux sauts, `192.0.2.1` puis `198.51.100.10`.
5. Sur R1 : `show ip route connected` : les deux réseaux directement connectés (`C`).

### Voir le rôle de la passerelle

La **passerelle par défaut** est l’adresse du routeur auquel un ordinateur confie les paquets destinés à un autre réseau. PC-1 compare l’adresse de destination à son propre réseau (`192.0.2.0/24`) :

- Si la destination est dans `192.0.2.0/24`, PC-1 envoie le paquet directement sur le réseau local.
- Si elle est dans un autre réseau, comme `198.51.100.0/24`, PC-1 l’envoie à sa passerelle `192.0.2.1`. R1 le route ensuite vers le réseau de PC-2.

Pour le vérifier, retire temporairement la passerelle de PC-1 :

```text
PC-1> ip 192.0.2.10/24
PC-1> ping 192.0.2.1 -c 3
PC-1> ping 198.51.100.10 -c 3
```

**Explication :**

- `ip 192.0.2.10/24` (sans passerelle) : efface temporairement la passerelle par défaut de `PC-1` pour isoler le trafic local du trafic routé.

Le premier ping répond : `192.0.2.1` est sur le réseau local de PC-1, donc la passerelle n’est pas nécessaire pour l’atteindre. Le second échoue : sans passerelle, PC-1 n’a pas de prochain saut pour joindre `198.51.100.10`. Cela ne signifie pas que PC-2 est en panne.

Rétablis ensuite la configuration et vérifie de nouveau le ping vers PC-2 :

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
PC-1> ping 198.51.100.10 -c 3
```

Cette fois, PC-1 remet à R1 les paquets destinés au réseau distant, et le ping doit répondre.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le ping vers la passerelle échoue | `show ip interface brief` sur R1 : f0/0 doit être `up up`. L'adresse du PC est-elle dans `192.0.2.0/24` ? |
| Le ping vers la passerelle marche, pas celui vers l'autre réseau | Passerelle du PC (`show ip`) puis passerelle de PC-2. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Configurer les interfaces `FastEthernet0/0` et `GigabitEthernet1/0` de `R1` comme passerelles des deux LAN.
- [ ] Configurer l'adresse IP et la passerelle par défaut sur `PC-1` et `PC-2`.
- [ ] Tester la connectivité du plus proche au plus loin (`192.0.2.1`, `198.51.100.1`, puis `198.51.100.10`).
- [ ] Vérifier les deux sauts avec `trace 198.51.100.10` et les réseaux connectés (`C`) avec `show ip route connected` sur `R1`.
- [ ] Démontrer puis rétablir le rôle de la passerelle par défaut en la retirant temporairement de `PC-1`.

**Résultat attendu :** `PC-1` et `PC-2` communiquent à travers `R1`, et vous savez expliquer pourquoi la passerelle est indispensable vers un réseau distant.

**Suite : [lab 04](lab-04-intermediaire-ping-etendu-traceroute.md).**
