# Lab 01 — Observer ARP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ARP-7C3AED?style=for-the-badge" alt="Domaine arp">
</div>

**Niveau : Junior**

## Objectif

Lire les tables ARP d'un PC et d'un routeur, provoquer une entrée `Incomplete`, et relier ARP à la table MAC du switch.

## Scénario professionnel

Vous êtes technicien réseau junior chargé d'auditer un petit segment local (`192.0.2.0/24`) composé de `PC-1`, `PC-2`, du switch `SW1` et du routeur `R1`. Avant de diagnostiquer de futurs incidents, votre chef d'équipe souhaite que vous sachiez corréler les tables ARP des équipements avec la table MAC du commutateur.

Votre mission consiste à :

1. Déployer la configuration de `SW1`, `R1`, `PC-1` et `PC-2`.
2. Observer la création d'une entrée ARP dynamique sur `PC-1` et sur `R1` après un ping.
3. Tester une adresse inexistante (`192.0.2.99`) depuis `R1` afin d'identifier une entrée `Incomplete`.
4. Comparer les adresses apprises dans la table MAC dynamique de `SW1` avec celles des tables ARP.

## Topologie

```text
PC-1 ──(e0/1)── SW1 ──(e0/0)── (f0/0) R1
PC-2 ──(e0/2)──┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` |
| PC-1 | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |
| PC-2 | e0 | `192.0.2.11/24`, passerelle `192.0.2.1` |

## Prérequis

[Ping-ICMP, lab 01](../01-Ping-ICMP/lab-01-junior-premier-ping.md).

## Configuration

### SW1

```text
enable
configure terminal
hostname SW1
interface Ethernet0/0
 description VERS-R1
 switchport mode access
 no shutdown
exit
interface range Ethernet0/1 - 2
 description PC
 switchport mode access
 spanning-tree portfast
 no shutdown
end
write memory
```

**Explication :**

- `Ethernet0/0` (`VERS-R1`) : port d'accès relié au routeur `R1` sans `spanning-tree portfast` obligatoire.
- `Ethernet0/1 - 2` (`PC`) : ports d'accès avec `spanning-tree portfast` pour éviter le délai STP au branchement des postes.

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 description LAN
 ip address 192.0.2.1 255.255.255.0
 no shutdown
end
write memory
```

### PC-1 et PC-2

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
PC-2> ip 192.0.2.11/24 192.0.2.1
```

## Vérification

1. `PC-1> clear arp`, puis `arp` : la table est vide.
2. `PC-1> ping 192.0.2.11 -c 2`, puis `arp` : une entrée `192.0.2.11` avec la MAC de PC-2.
3. Sur R1 : `show ip arp`. Tu vois `192.0.2.1` (l'interface de R1, âge `-`) et, après un ping de R1 vers `192.0.2.10`, l'entrée de PC-1 avec son âge en minutes.
4. Sur R1 : `ping 192.0.2.99` (personne n'a cette adresse), puis `show ip arp`. L'entrée `192.0.2.99` est `Incomplete` : R1 a demandé « qui a cette adresse ? » et personne n'a répondu.
5. Sur SW1 : `show mac address-table dynamic`. Deux ou trois MAC : celles de PC-1, PC-2 et R1, chacune avec son port. L'adresse de `192.0.2.99` n'y est pas.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `arp` vide après le ping | Le ping a-t-il réussi ? Sans réponse, pas d'entrée. |
| `show ip arp` ne montre pas PC-1 | Fais d'abord `ping 192.0.2.10` depuis R1. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Configurer `SW1`, `R1`, `PC-1` et `PC-2` dans le réseau `192.0.2.0/24`.
- [ ] Vider le cache ARP de `PC-1` (`clear arp`) et vérifier sa création après `ping 192.0.2.11 -c 2`.
- [ ] Lire les entrées dynamiques et locales dans `show ip arp` sur `R1`.
- [ ] Provoquer puis identifier une entrée `Incomplete` en pinguant `192.0.2.99` depuis `R1`.
- [ ] Corréler les adresses MAC des tables ARP avec `show mac address-table dynamic` sur `SW1`.

**Résultat attendu :** vous savez lire et interpréter les tables ARP d'un PC et d'un routeur ainsi que leur lien avec la table MAC d'un switch.

**Suite : [lab 02](lab-02-intermediaire-arp-passerelle.md).**
