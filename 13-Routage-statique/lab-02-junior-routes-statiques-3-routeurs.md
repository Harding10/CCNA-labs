# Lab 02 — Routes statiques sur trois routeurs

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STATIC-ROUTING-7C3AED?style=for-the-badge" alt="Domaine static-routing">
</div>

**Niveau : Junior**

## Objectif

Relier deux LAN séparés par trois routeurs avec des routes statiques, comprendre la différence entre « prochain saut » et « interface de sortie », et voir pourquoi la seconde peut s'appuyer sur le proxy ARP.

## Scénario professionnel

Vous êtes technicien réseau et devez établir une connectivité fiable entre deux sites : le LAN A (`192.0.2.0/24`, PC-1) et le LAN C (`203.0.113.0/24`, PC-3 et PC-4), séparés par trois routeurs (R1, R2 et R3). L'équipe vous demande également de valider les bonnes pratiques d'écriture des routes statiques sur des liaisons Ethernet.

Votre mission consiste à :

1. Configurer les routes statiques aller et retour sur R1, R2 et R3 pour tous les LAN et liaisons inter-routeurs.
2. Vérifier la connectivité et le chemin emprunté entre PC-1, PC-3 et PC-4 avec `ping` et `trace`.
3. Tester une route ne spécifiant que l'interface de sortie et observer l'impact de la désactivation du proxy ARP sur R2.
4. Corriger la route en indiquant à la fois l'interface de sortie et le prochain saut.

## Topologie

```text
PC-1 ─(e0/1) SW-1 (e0/0)─(f0/0) R1 (g1/0)─(f0/0) R2 (g1/0)─(f0/0) R3 (g1/0)─(e0/0) SW-3 ─(e0/1) PC-3
```

Le détail des adresses est dans le [README](README.md). PC-4 (`203.0.113.200`) se branche sur `SW-3 e0/2` ; il sert au lab 05.

## Prérequis

[Lab 01](lab-01-junior-lire-table-routage.md).

## Configuration

### SW-1 et SW-3

```text
enable
configure terminal
hostname SW-1
interface range Ethernet0/0 - 2
 switchport mode access
 no shutdown
exit
interface range Ethernet0/1 - 2
 spanning-tree portfast
end
write memory
```

Même configuration sur SW-3, avec `hostname SW-3`.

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
 description VERS-R2
 ip address 10.0.12.1 255.255.255.252
 no shutdown
exit
ip route 203.0.113.0 255.255.255.0 10.0.12.2
ip route 10.0.23.0 255.255.255.252 10.0.12.2
end
write memory
```

**Explication :**

- `ip route 203.0.113.0 255.255.255.0 10.0.12.2` : route le trafic destiné au LAN C via R2.
- `ip route 10.0.23.0 255.255.255.252 10.0.12.2` : permet à R1 de joindre et de répondre au lien intermédiaire `10.0.23.0/30`.
- `description` : documente le rôle de chaque interface (`LAN-A`, `VERS-R2`) dans la configuration.

### R2

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 description VERS-R1
 ip address 10.0.12.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet1/0
 description VERS-R3
 ip address 10.0.23.1 255.255.255.252
 no shutdown
exit
ip route 192.0.2.0 255.255.255.0 10.0.12.1
ip route 203.0.113.0 255.255.255.0 10.0.23.2
end
write memory
```

### R3

```text
enable
configure terminal
hostname R3
interface FastEthernet0/0
 description VERS-R2
 ip address 10.0.23.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet1/0
 description LAN-C
 ip address 203.0.113.1 255.255.255.0
 no shutdown
exit
ip route 192.0.2.0 255.255.255.0 10.0.23.1
ip route 10.0.12.0 255.255.255.252 10.0.23.1
end
write memory
```

### PC

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
PC-3> ip 203.0.113.10/24 203.0.113.1
PC-4> ip 203.0.113.200/24 203.0.113.1
```

## Vérification

1. `show ip route static` sur chaque routeur : les routes écrites ci-dessus, avec `[1/0]`.
2. `PC-1> ping 203.0.113.10 -c 3` et `PC-1> ping 203.0.113.200 -c 3` : succès.
3. `PC-3> ping 192.0.2.10 -c 3` : succès dans l'autre sens.
4. `PC-1> trace 203.0.113.10` : quatre sauts, `192.0.2.1`, `10.0.12.2`, `10.0.23.2`, puis `203.0.113.10`.

**Règle :** chaque routeur doit connaître **tous** les réseaux de la maquette, y compris les liaisons entre routeurs : à l'aller **et** au retour.

## Expérience — l'interface de sortie à la place du prochain saut

Sur R1, remplace la route vers le LAN C :

```text
configure terminal
no ip route 203.0.113.0 255.255.255.0 10.0.12.2
ip route 203.0.113.0 255.255.255.0 GigabitEthernet1/0
end
```

**Explication :**

- `ip route ... GigabitEthernet1/0` : route statique ne précisant que l'interface de sortie ; sur Ethernet, elle apparaît comme directement connectée et provoque une requête ARP par destination (dépendant du proxy ARP sur R2).

1. `show ip route 203.0.113.10` : la route apparaît comme `directly connected, GigabitEthernet1/0`.
2. `PC-1> ping 203.0.113.10 -c 3` : **fonctionne**. R1 envoie une demande ARP **pour la destination finale** sur le lien, et R2 y répond à la place de PC-3 grâce au proxy ARP.
3. Sur R2 : `interface FastEthernet0/0` puis `no ip proxy-arp`. Sur R1 : `clear arp-cache`. Retente le ping : **échec**. Personne ne répond à l'ARP.
4. Corrige avec une route qui indique les deux :

```text
configure terminal
no ip route 203.0.113.0 255.255.255.0 GigabitEthernet1/0
ip route 203.0.113.0 255.255.255.0 GigabitEthernet1/0 10.0.12.2
end
```

**Explication :**

- `GigabitEthernet1/0 10.0.12.2` : route entièrement spécifiée (interface de sortie **et** prochain saut), ce qui évite le recours au proxy ARP sur une liaison Ethernet.

5. Sur R2, remets `ip proxy-arp` sur `FastEthernet0/0`.

## À retenir

Sur un lien Ethernet, écris toujours le **prochain saut** (ou l'interface **et** le prochain saut). L'interface seule ne marche que grâce au proxy ARP, ce qui est fragile et charge le réseau.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le ping aller-retour échoue | `show ip route` sur chaque routeur : y a-t-il une route vers **les deux** LAN et vers les liaisons ? |
| `trace` s'arrête sur des `*` | Le dernier routeur affiché ne sait pas renvoyer sa réponse. |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Configurer les routes statiques aller et retour sur R1, R2 et R3 pour les deux LAN et les deux liens `/30`.
- [ ] Vérifier les routes installées avec `show ip route static` sur chaque routeur.
- [ ] Valider la connectivité de PC-1 vers PC-3 (`203.0.113.10`) et PC-4 (`203.0.113.200`) ainsi que le sens inverse.
- [ ] Retrouver les quatre sauts attendus avec `PC-1> trace 203.0.113.10` (`192.0.2.1`, `10.0.12.2`, `10.0.23.2`, `203.0.113.10`).
- [ ] Démontrer la dépendance au proxy ARP d'une route à interface seule et corriger avec interface + prochain saut (`GigabitEthernet1/0 10.0.12.2`).

**Résultat attendu :** être capable d'interconnecter plusieurs routeurs par routage statique complet et d'écrire correctement les routes sur lien Ethernet.

**Suite : [lab 03](lab-03-intermediaire-route-par-defaut.md).**
