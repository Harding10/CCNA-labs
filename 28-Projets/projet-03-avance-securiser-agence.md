# Projet 03 — Sécuriser l'agence

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

**Niveau : Avancé**

## Cahier des charges

L'agence fonctionne et sort sur Internet (projets 01 et 02). Elle doit maintenant être protégée.

À réaliser :

1. **Isoler les invités** : le VLAN 20 peut obtenir une adresse, interroger le DNS de R1, joindre sa passerelle et sortir sur Internet. Il ne peut pas atteindre le VLAN 10 ni les liaisons internes.
2. **Administrer R1 en SSH seulement**, avec un compte nommé, et uniquement depuis le VLAN 10.
3. **Un seul appareil par port d'accès** : Port Security avec mémorisation de la MAC.
4. **Aucun faux serveur DHCP** : DHCP Snooping sur les deux VLAN, avec les trunks de confiance.
5. **Aucun switch intrus** sur les ports des PC : BPDU Guard.

## Scénario professionnel

Vous êtes administrateur réseau et un audit de sécurité interne relève plusieurs risques sur le réseau de l'agence déjà en production : accès invités non cloisonné, administration distante insuffisamment restreinte et ports d'accès exposés. La direction vous charge de durcir R1, SW1 et SW2 sans interrompre l'accès Internet des utilisateurs légitimes.

Votre mission consiste à :

1. Filtrer le trafic du VLAN 20 avec l'ACL `INVITES-IN` pour préserver DHCP, DNS et Internet tout en bloquant l'accès interne.
2. Restreindre l'administration de R1 à SSHv2 depuis le VLAN 10 uniquement via `VTY-ADMIN`.
3. Activer Port Security, DHCP Snooping (avec trunks fiables) et BPDU Guard sur SW1 et SW2.
4. Exécuter le plan de tests complet et résoudre les deux défis de dépannage sécurité.

## Topologie

Celle des projets 01 et 02. Aucun nouvel équipement.

## Prérequis

Les projets 01 et 02 fonctionnent. Ce projet **ajoute** de la configuration. Si ton image de switch refuse `ip dhcp snooping`, passe l'étape 4 et note-le.

## Solution

### R1 (ajouts)

```text
configure terminal
ip access-list extended INVITES-IN
 remark DHCP des invites
 permit udp any eq bootpc any eq bootps
 remark DNS et ping vers la passerelle
 permit udp 198.51.100.0 0.0.0.255 host 198.51.100.1 eq domain
 permit icmp 198.51.100.0 0.0.0.255 host 198.51.100.1 echo
 remark Pas d acces au reseau interne
 deny ip 198.51.100.0 0.0.0.255 192.0.2.0 0.0.0.255
 deny ip 198.51.100.0 0.0.0.255 10.0.0.0 0.255.255.255
 remark Internet pour le reste
 permit ip 198.51.100.0 0.0.0.255 any
exit
interface FastEthernet0/0.20
 ip access-group INVITES-IN in
exit
ip ssh version 2
username admin privilege 15 secret Lab-Admin-2026
crypto key generate rsa modulus 2048
enable secret Lab-Enable-2026
ip access-list standard VTY-ADMIN
 permit 192.0.2.0 0.0.0.255
exit
line vty 0 4
 access-class VTY-ADMIN in
 login local
 transport input ssh
 exec-timeout 5 0
end
write memory
```

Le nom de domaine `lab.test` est déjà défini au projet 01 : il est nécessaire à la génération de la clé.

### SW1 et SW2 (ajouts)

Sur **SW1** :

```text
configure terminal
ip dhcp snooping
ip dhcp snooping vlan 10,20
no ip dhcp snooping information option
interface range Ethernet0/0 - 1
 ip dhcp snooping trust
exit
interface range Ethernet0/2 - 3
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 spanning-tree bpduguard enable
end
write memory
```

Sur **SW2** :

```text
configure terminal
ip dhcp snooping
ip dhcp snooping vlan 10,20
no ip dhcp snooping information option
interface Ethernet0/0
 ip dhcp snooping trust
exit
interface range Ethernet0/2 - 3
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation shutdown
 spanning-tree bpduguard enable
end
write memory
```

Après ces ajouts, redemande une adresse aux PC (`ip dhcp -x` puis `ip dhcp`) : le snooping construit ses liaisons à partir des échanges DHCP qu'il voit.

## Liste de tests

| # | Test | Résultat attendu |
|---|---|---|
| 1 | `PC-1> ping 192.0.2.1` | Réponse |
| 2 | `PC-1> ping <adresse de PC-2>` | Réponse |
| 3 | `PC-3> ping 198.51.100.1` | Réponse (passerelle des invités) |
| 4 | `PC-3> ping 198.18.0.1` | Réponse (Internet, projet 02) |
| 5 | `PC-3> ping 192.0.2.100` | **Échec** : refusé par `INVITES-IN` |
| 6 | `PC-3> ping 10.0.12.1` | **Échec** : liaison interne protégée |
| 7 | `PC-1> ping <adresse de PC-3>` | **Échec** : la réponse du PC invité est refusée par l'ACL, qui ne garde pas l'état des connexions |
| 8 | `PC-3> ip dhcp -x` puis `ip dhcp` | Une adresse en `198.51.100.x` : l'ACL laisse passer DHCP |
| 9 | R1 : `show access-lists INVITES-IN` | Les compteurs des lignes `permit` et `deny` ont augmenté |
| 10 | R1 : `show ip ssh` | SSH 2.0 activé |
| 11 | R1 : `show running-config | section line vty` | `access-class VTY-ADMIN in`, `transport input ssh` |
| 12 | SW1 : `show port-security interface Ethernet0/2` | `Secure-up`, une MAC apprise |
| 13 | SW1 : `show ip dhcp snooping binding` | Les liaisons des PC de SW1 |
| 14 | Branche un autre PC à la place de PC-1 sur `SW1 e0/2` | Le port passe en `err-disabled` (`show interfaces status err-disabled`) |

## À retenir

- La sécurité se fait **par couches** : ACL (routeur), SSH et ses limites d'accès (administration), Port Security, DHCP Snooping et BPDU Guard (switch).
- L'ACL est sans état : refuser un sens refuse aussi les réponses de l'autre. Les pare-feu à état règlent cela.
- Chaque protection a besoin de ses ports de confiance bien posés : les trunks pour DHCP Snooping.

## Défis de dépannage

1. Sur SW2 : `interface Ethernet0/0` puis `no ip dhcp snooping trust`. Que se passe-t-il pour les PC de SW2 ?
2. Sur R1 : retire la première ligne `permit udp any eq bootpc any eq bootps` de `INVITES-IN`. Que perdent les invités ?

### Solutions

1. Les PC de SW2 n'obtiennent plus d'adresse : les offres de R1 arrivent sur un trunk non fiable et sont jetées. `show ip dhcp snooping` ne liste plus `e0/0` comme fiable. Correction : `ip dhcp snooping trust`.
2. Les invités ne peuvent plus obtenir d'adresse DHCP : leur demande (diffusion, source `0.0.0.0`) ne correspond à aucune autre ligne et tombe dans les `deny`. Correction : remettre la ligne `permit udp any eq bootpc any eq bootps`.
