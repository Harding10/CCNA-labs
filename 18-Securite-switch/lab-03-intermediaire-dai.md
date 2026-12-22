# Lab 03 — Inspection ARP dynamique (DAI)

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCH-SECURITY-7C3AED?style=for-the-badge" alt="Domaine switch-security">
</div>

**Niveau : Intermédiaire**

## Objectif

Empêcher l'usurpation ARP : le switch compare chaque message ARP avec la table de DHCP Snooping et jette ceux qui ne correspondent pas. Un hôte à adresse fixe doit être déclaré explicitement.

## Scénario professionnel

Vous êtes administrateur réseau sur un réseau d'entreprise déjà protégé par DHCP Snooping sur le VLAN 10 `BUREAU` du switch SW1, avec R1 (`192.0.2.1/24`) comme serveur DHCP légitime.

Pour contrer les risques d'usurpation ARP sur le LAN, la direction sécurité demande d'activer l'inspection ARP dynamique (DAI). Le poste PC-1 utilise DHCP, tandis que PC-2 possède une adresse statique (`192.0.2.50/24`) qui devra être prise en compte explicitement.

Votre mission consiste à :

1. Activer DAI sur le VLAN 10 de SW1 et déclarer le port `e0/0` vers R1 comme port de confiance.
2. Vérifier que PC-1 communique normalement avec R1 tandis que les requêtes ARP de PC-2 sont rejetées.
3. Consulter les journaux et les statistiques DAI ainsi que la table de liaisons DHCP Snooping.
4. Créer une ACL ARP (`STATIQUES`) autorisant le couple IP/MAC de PC-2 et valider le retour de sa connectivité.

## Topologie

La maquette commune du [README](README.md), sans R2.

```text
PC-1 ──(e0/1)┐
PC-2 ──(e0/2)┘ SW1 ──(e0/0)──── (f0/0) R1
```

| Équipement | Adresse |
|---|---|
| R1 | `192.0.2.1/24` (serveur DHCP) |
| PC-1 | DHCP |
| PC-2 | `192.0.2.50/24` **fixe**, passerelle `192.0.2.1` |

## Prérequis

[Lab 02](lab-02-intermediaire-dhcp-snooping.md). DAI s'appuie sur la table de DHCP Snooping. Si `ip arp inspection` est refusé, ton image de switch ne le gère pas : ce lab n'est pas possible dessus.

## Configuration

### R1

Identique au lab 02 (pool `BUREAU`, `.100` à `.149`).

### SW1

Reprends la configuration du lab 02 avec le snooping (VLAN 10, `trust` sur `e0/0`, `no ip dhcp snooping information option`), puis ajoute :

```text
configure terminal
ip arp inspection vlan 10
interface Ethernet0/0
 ip arp inspection trust
end
write memory
```

### PC

```text
PC-1> ip dhcp
PC-2> ip 192.0.2.50/24 192.0.2.1
```

## Vérification

1. `PC-1> ping 192.0.2.1 -c 3` : succès. PC-1 a une entrée dans la table de snooping : ses ARP sont acceptés.
2. `PC-2> ping 192.0.2.1 -c 3` : **échec**. PC-2 n'a pas de bail DHCP, donc aucune entrée : ses ARP sont jetés.
3. Console de SW1 : un message `%SW_DAI-4-DHCP_SNOOPING_DENY` indique des ARP invalides sur `e0/2`.
4. Sur SW1 : `show ip arp inspection vlan 10`. DAI est actif pour le VLAN 10.
5. Sur SW1 : `show ip arp inspection statistics vlan 10`. Colonne `DHCP Drops` en hausse.
6. Sur SW1 : `show ip dhcp snooping binding`. Seul PC-1 est listé.

## Déclarer un hôte à adresse fixe

1. Relève la MAC de PC-2 : `PC-2> show ip` (ligne `MAC`). Au format Cisco, par exemple `0050.7966.6802`.
2. Sur SW1 :

```text
configure terminal
arp access-list STATIQUES
 permit ip host 192.0.2.50 mac host 0050.7966.6802
exit
ip arp inspection filter STATIQUES vlan 10
end
write memory
```

Remplace la MAC par celle de ton PC-2.

3. `PC-2> ping 192.0.2.1 -c 3` : succès. Seule la paire `192.0.2.50` / MAC déclarée est acceptée.

## À retenir

- Ports de confiance : vers le routeur et vers les autres switches.
- DAI ne protège **que** les VLAN où il est activé, et il se base sur le binding DHCP. Pour les adresses fixes, une ACL ARP.
- Un attaquant qui répond « 192.0.2.1 est à ma MAC » est bloqué : sa paire IP/MAC ne correspond à aucune entrée.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Tous les PC perdent la passerelle | `f0/0` est-il en `ip arp inspection trust` ? |
| PC-1 est bloqué aussi | PC-1 a-t-il bien reçu son adresse **après** l'activation du snooping ? Sinon `ip dhcp -x` puis `ip dhcp`. |

**Suite : [lab 04](lab-04-intermediaire-durcir-ports.md).**
