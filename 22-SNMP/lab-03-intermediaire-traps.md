# Lab 03 — Alertes SNMP (traps)

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SNMP-7C3AED?style=for-the-badge" alt="Domaine snmp">
</div>

**Niveau : Intermédiaire**

## Objectif

Au lieu d'attendre qu'on l'interroge, R1 prévient lui-même ta machine quand une interface change d'état. Tu reçois les alertes `linkDown` et `linkUp` avec `snmptrapd`.

## Scénario professionnel

Vous êtes administrateur réseau et l'interrogation SNMP périodique ne suffit plus : lors d'une coupure d'interface, votre équipe veut être alertée immédiatement sans attendre le prochain cycle de collecte.

Vous devez configurer le routeur R1 pour qu'il transmette des alertes SNMP (`linkDown`/`linkUp`) au collecteur `snmptrapd` exécuté sur votre poste (`192.168.122.1`), en utilisant `Loopback10` (`10.10.10.1/32`) pour simuler les changements d'état.

Votre mission consiste à :

1. Configurer sur R1 l'interface `Loopback10`, l'activation des traps `linkdown` et `linkup`, la cible `192.168.122.1` et l'interface source.
2. Préparer et démarrer le récepteur `snmptrapd` sur votre machine avec la communauté dédiée aux alertes.
3. Provoquer la désactivation puis la réactivation de `Loopback10` et observer les alertes `linkDown` et `linkUp`.
4. Vérifier les compteurs de traps et le récepteur déclaré sur R1 avec `show snmp` et `show snmp host`.

## Topologie

Celle du [lab 01](lab-01-junior-snmpv2c.md) : R1 relié au nœud NAT, ta machine comme récepteur (`192.168.122.1`). On ajoute `Loopback10` sur R1 pour provoquer des alertes sans toucher à la liaison.

## Prérequis

[Lab 01](lab-01-junior-snmpv2c.md). `snmptrapd` installé sur ta machine (`sudo apt install snmptrapd`).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface FastEthernet0/0
 ip address dhcp
 no shutdown
exit
interface Loopback10
 ip address 10.10.10.1 255.255.255.255
exit
snmp-server community Lab-Lecture-2026 RO
snmp-server enable traps snmp linkdown linkup
snmp-server host 192.168.122.1 version 2c Lab-Trap-2026
snmp-server trap-source FastEthernet0/0
end
write memory
```

- `snmp-server enable traps snmp linkdown linkup` : choisit les événements signalés.
- `snmp-server host ... version 2c Lab-Trap-2026` : l'adresse du récepteur et la communauté utilisée dans les alertes.

### Ta machine : le récepteur

Crée un fichier `snmptrapd.conf` :

```text
authCommunity log Lab-Trap-2026
```

Lance le récepteur au premier plan :

```text
sudo snmptrapd -f -Lo -c ./snmptrapd.conf
```

`-f` : au premier plan. `-Lo` : affiche sur la sortie standard.

## Vérification

1. Sur R1 : `interface Loopback10` puis `shutdown`.
2. Sur ta machine, `snmptrapd` affiche une alerte avec l'adresse de R1, et le texte `linkDown`, `ifIndex`, `ifDescr = Loopback10`.
3. Sur R1 : `no shutdown`. Une alerte `linkUp` suit.
4. Sur R1 : `show snmp`. Les compteurs `SNMP packets output` et `Trap PDU` ont augmenté.
5. Sur R1 : `show snmp host`. Le récepteur et la communauté sont listés.

### Traps et informs

| | Trap | Inform |
|---|---|---|
| Accusé de réception | Non | Oui |
| Perte possible | Oui | Non (renvoyé) |
| Configuration | `snmp-server host ... version 2c` | `snmp-server host ... informs version 2c` |

## À retenir

- Interrogation (`snmpget`) : tu demandes quand tu veux. Alerte (trap) : l'équipement prévient dès qu'un événement survient.
- Les deux se complètent : les alertes donnent la réactivité, l'interrogation donne la mesure régulière.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Aucune alerte reçue | Ping de R1 vers `192.168.122.1` ? `snmptrapd` tourne-t-il avec la bonne communauté (`Lab-Trap-2026`) ? Un pare-feu local bloque-t-il UDP 162 ? |
| `show snmp host` est vide | `snmp-server host` est-il dans la configuration ? |
