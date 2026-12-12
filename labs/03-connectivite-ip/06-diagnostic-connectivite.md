# Lab 06 — Diagnostic de connectivité IP

## Fiche

- **Niveau :** Avancé
- **Durée :** 90 à 120 minutes
- **Scénario :** PC-A ne peut plus joindre un serveur. Le technicien doit
  isoler la panne par tests de proximité, injecter chaque incident
  séparément, consigner le symptôme, corriger et prouver le rétablissement.
- **Objectifs :** diagnostiquer couche physique/VLAN, adressage, passerelle,
  routage aller et retour avec des commandes IOS et des tests de bout en bout.
- **Matériel requis :** deux routeurs Cisco IOS, deux commutateurs Cisco
  2960 (ou équivalent L2), PC-A et serveur/PC-B. Topologie sans trunk :
  chaque routeur dessert un seul VLAN sur son interface physique.

## Topologie et adressage

Connecter PC-A à SW1 Fa0/1, SW1 Fa0/2 à R1 G0/0, R1 G0/1 à R2 G0/0,
R2 G0/1 à SW2 Fa0/2 et serveur/PC-B à SW2 Fa0/1.

| Nœud / interface | Adresse ou configuration |
|---|---|
| PC-A | 192.168.10.10/24, passerelle 192.168.10.1 |
| SW1 Fa0/1–2 | accès VLAN 10 |
| R1 G0/0 | 192.168.10.1/24 |
| R1 G0/1 | 10.0.12.1/30 |
| R2 G0/0 | 10.0.12.2/30 |
| R2 G0/1 | 192.168.20.1/24 |
| SW2 Fa0/1–2 | accès VLAN 20 |
| Serveur / PC-B | 192.168.20.10/24, passerelle 192.168.20.1 |

## Configuration nominale complète

R1 :

```text
R1
enable
configure terminal
interface g0/0
 ip address 192.168.10.1 255.255.255.0
 no shutdown
interface g0/1
 ip address 10.0.12.1 255.255.255.252
 no shutdown
ip route 192.168.20.0 255.255.255.0 10.0.12.2
end
```

R2 :

```text
R2
enable
configure terminal
interface g0/0
 ip address 10.0.12.2 255.255.255.252
 no shutdown
interface g0/1
 ip address 192.168.20.1 255.255.255.0
 no shutdown
ip route 192.168.10.0 255.255.255.0 10.0.12.1
end
```

SW1 :

```text
SW1
enable
configure terminal
vlan 10
 name SITE_A
interface range fa0/1 - 2
 switchport mode access
 switchport access vlan 10
 no shutdown
end
```

SW2 :

```text
SW2
enable
configure terminal
vlan 20
 name SITE_B
interface range fa0/1 - 2
 switchport mode access
 switchport access vlan 20
 no shutdown
end
```

Configurer les hôtes : PC-A `192.168.10.10`, masque
`255.255.255.0`, passerelle `192.168.10.1`; serveur
`192.168.20.10`, masque `255.255.255.0`, passerelle `192.168.20.1`.
Les valeurs sont saisies dans l’outil IP de l’hôte/émulateur.

## Contrôle de l’état nominal

Avant d’injecter une panne, exécuter et noter :

```text
SW1# show vlan brief
SW2# show vlan brief
R1# show ip interface brief
R1# show ip route
R2# show ip interface brief
R2# show ip route
R1# ping 10.0.12.2
R1# ping 192.168.20.10
R2# ping 192.168.10.10
```

Depuis PC-A, pinguer `192.168.10.1`, `10.0.12.2` et
`192.168.20.10`; depuis le serveur, pinguer `192.168.20.1` et
`192.168.10.10`. Ne poursuivre que lorsque l’état nominal fonctionne
dans les deux sens.

## Pannes injectées et corrections

Une seule panne à la fois. Après chaque exercice, appliquer le correctif,
confirmer le ping dans les deux sens et rétablir l’état nominal avant de
passer au suivant.

| Panne injectée | Diagnostic et symptôme attendu | Correction exacte |
|---|---|---|
| R1–R2 arrêté | Sur R1 `show ip interface brief` indique l’interface down; PC-A joint sa passerelle mais pas le transit ou le serveur. | `R1(config)# interface g0/1`, puis `no shutdown`. |
| Masque PC-A incorrect | Changer le masque PC-A en `/16`. Le poste considère `192.168.20.10` comme local et n’envoie pas au routeur; contrôler la configuration IP et la résolution locale. | Remettre masque `255.255.255.0` et passerelle `192.168.10.1`. |
| Passerelle PC-A incorrecte | Donner au PC une autre passerelle (ex. `192.168.10.254`). La communication locale fonctionne, le réseau distant échoue. | Remettre la passerelle `192.168.10.1`. |
| Route de retour absente | Supprimer sur R2 sa route vers le LAN de PC-A. Le trajet aller atteint le serveur, mais les réponses ne reviennent pas. | Reconfigurer la route sur R2 avec la commande ci-dessous. |
| VLAN d’accès erroné | Créer VLAN 99 et basculer SW1 Fa0/1 en VLAN 99. PC-A ne joint plus la passerelle; examiner `show vlan brief`. | Remettre SW1 Fa0/1 dans VLAN 10 avec les commandes ci-dessous. |

Injection de la panne de lien :

```text
R1# configure terminal
R1(config)# interface g0/1
R1(config-if)# shutdown
R1(config-if)# end
```

Le corriger avec `configure terminal`, `interface g0/1`, `no shutdown`,
`end`. Pour les deux pannes de paramètres PC, injecter en modifiant dans
l’outil IP les champs suivants, puis les remettre comme indiqué :

- masque incorrect : `255.255.0.0` au lieu de `255.255.255.0`;
- passerelle incorrecte : `192.168.10.254` au lieu de `192.168.10.1`.

Panne et correction de route de retour :

```text
R2# configure terminal
R2(config)# no ip route 192.168.10.0 255.255.255.0 10.0.12.1
R2(config)# end
```

Après constat, réparer :

```text
R2# configure terminal
R2(config)# ip route 192.168.10.0 255.255.255.0 10.0.12.1
R2(config)# end
```

Panne et correction VLAN SW1 :

```text
SW1# configure terminal
SW1(config)# vlan 99
SW1(config-vlan)# exit
SW1(config)# interface fa0/1
SW1(config-if)# switchport access vlan 99
SW1(config-if)# end
```

```text
SW1# configure terminal
SW1(config)# interface fa0/1
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 10
SW1(config-if)# no shutdown
SW1(config-if)# end
```

Pour les pannes d’adresse et de passerelle, effectuer la modification et
la correction dans l’outil IP du PC; vérifier à chaque fois adresse,
masque et passerelle. Pour la panne d’interface, restaurer avec
`interface g0/1` puis `no shutdown`.

## Vérification et critères de réussite

Utiliser selon le cas :

```text
show ip interface brief
show interfaces status
show vlan brief
show interfaces fa0/1 switchport
show ip route
show ip route 192.168.10.10
show ip route 192.168.20.10
ping 192.168.10.1
ping 10.0.12.2
ping 192.168.20.10
traceroute 192.168.20.10
```

Sur les PC, vérifier les paramètres IP puis utiliser `ping`/`tracert`.
**Réussite :** pour chacune des cinq pannes, le compte rendu identifie
avant toute modification le symptôme, la commande/observation de diagnostic
et la cause; la correction rétablit les pings de bout en bout dans les deux
sens; l’état nominal final est identique au plan et les interfaces ne
restent pas arrêtées. En cas de filtrage ICMP sur l’hôte, documenter le
filtrage et vérifier les routes/interfaces avec les pings lancés depuis
les routeurs.
