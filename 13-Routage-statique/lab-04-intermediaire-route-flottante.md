# Lab 04 — Route flottante (lien de secours)

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STATIC-ROUTING-7C3AED?style=for-the-badge" alt="Domaine static-routing">
</div>

**Niveau : Intermédiaire**

## Objectif

Configurer deux routes vers le même réseau : une principale, et une de secours qui n'apparaît dans la table que si la première disparaît. Tu coupes le lien principal et tu vérifies que le trafic bascule.

## Scénario professionnel

Vous êtes administrateur réseau chargé de renforcer la disponibilité du LAN A (`192.0.2.0/24`, PC-1) vers le réseau distant `203.0.113.0/24` situé derrière R2. Pour maintenir le service en cas de défaillance du lien principal (`10.0.12.0/30`), votre entreprise a souscrit une liaison de secours (`10.0.13.0/30`) devant prendre le relais automatiquement.

Votre mission consiste à :

1. Configurer les routes principales et les routes flottantes de secours (distance administrative `200`) sur R1 et R2.
2. Vérifier qu'en état normal seule la route principale apparaît dans la table de routage.
3. Simuler la coupure du lien principal aux deux extrémités et confirmer la bascule du trafic sur `10.0.13.0/30`.
4. Rétablir le lien principal et valider le retour automatique sur le chemin nominal.

## Topologie

```text
                      ┌──(e0/1)── lien principal ──(e0/0)──┐
PC-1 ─ SW-1 ─(e0/0) R1                                        R2 ── Loopback0
                      └──(g2/0)── lien de secours ─(g1/0)──┘
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | f0/0 | `192.0.2.1/24` (LAN A) |
| R1 | g1/0 | `10.0.12.1/30` (principal) |
| R1 | g2/0 | `10.0.13.1/30` (secours) |
| R2 | f0/0 | `10.0.12.2/30` (principal) |
| R2 | g1/0 | `10.0.13.2/30` (secours) |
| R2 | Loopback0 | `203.0.113.1/24` (réseau distant) |
| PC-1 | e0 | `192.0.2.10/24`, passerelle `192.0.2.1` |

## Prérequis

[Lab 03](lab-03-intermediaire-route-par-defaut.md).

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
 description LIEN-PRINCIPAL
 ip address 10.0.12.1 255.255.255.252
 no shutdown
exit
interface GigabitEthernet2/0
 description LIEN-SECOURS
 ip address 10.0.13.1 255.255.255.252
 no shutdown
exit
ip route 203.0.113.0 255.255.255.0 10.0.12.2
ip route 203.0.113.0 255.255.255.0 10.0.13.2 200
end
write memory
```

**Explication :**

- `ip route ... 10.0.12.2` : route principale avec la distance administrative par défaut (`1`).
- `ip route ... 10.0.13.2 200` : route statique flottante de secours ; sa distance administrative `200` la maintient hors de la table tant que la route principale est active.

Le `200` à la fin de la seconde route est sa **distance administrative** : plus elle est haute, moins la route est préférée (une route statique normale vaut 1).

### R2

```text
enable
configure terminal
hostname R2
interface FastEthernet0/0
 description LIEN-PRINCIPAL
 ip address 10.0.12.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet1/0
 description LIEN-SECOURS
 ip address 10.0.13.2 255.255.255.252
 no shutdown
exit
interface Loopback0
 ip address 203.0.113.1 255.255.255.0
exit
ip route 192.0.2.0 255.255.255.0 10.0.12.1
ip route 192.0.2.0 255.255.255.0 10.0.13.1 200
end
write memory
```

### PC-1

```text
PC-1> ip 192.0.2.10/24 192.0.2.1
```

## Vérification

### État normal

1. Sur R1 : `show ip route 203.0.113.0`. Une seule route active, `via 10.0.12.2`, `[1/0]`.
2. Sur R1 : `show running-config | include ip route`. Les deux routes sont écrites, mais la seconde n'est pas dans la table de routage.
3. `PC-1> ping 203.0.113.1 -c 3` : succès.

### Bascule

1. Lance `PC-1> ping 203.0.113.1 -t`.
2. Coupe le lien principal **aux deux extrémités** :
   - sur R1 : `interface GigabitEthernet1/0` puis `shutdown` ;
   - sur R2 : `interface FastEthernet0/0` puis `shutdown`.
3. Quelques pings se perdent, puis les réponses reviennent. Sur R1 : `show ip route 203.0.113.0` : la route passe par `10.0.13.2` avec `[200/0]`.
4. Remets `no shutdown` aux deux extrémités : la route principale revient, `[1/0]`.

## À retenir

- Une route flottante est une route normale avec une distance administrative plus haute. Elle reste cachée tant que la meilleure route existe.
- Il faut une route de secours **dans les deux sens** : aller sur R1, retour sur R2.
- Elle ne réagit que si l'interface du routeur lui-même tombe. Si la panne est plus loin sur le chemin, la route principale reste active et le trafic se perd : il faudrait un mécanisme de surveillance, qui dépasse ce dossier.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Le ping ne reprend pas après la coupure | La route de secours existe-t-elle sur **R2** aussi (`show running-config | include ip route`) ? |
| Les deux routes sont dans la table | La distance `200` est-elle bien écrite après le prochain saut ? |

## Validation du laboratoire

Avant de passer au laboratoire suivant, vérifiez que vous êtes capable de :

- [ ] Configurer les routes principales et flottantes (AD `200`) dans les deux sens sur R1 et R2.
- [ ] Vérifier en état normal que `show ip route 203.0.113.0` affiche uniquement `via 10.0.12.2` (`[1/0]`) tandis que `show running-config | include ip route` montre les deux.
- [ ] Couper le lien principal aux deux extrémités et constater la bascule vers `10.0.13.2` (`[200/0]`) ainsi que la reprise du ping continu.
- [ ] Réactiver le lien principal et confirmer le retour automatique de la route `[1/0]` via `10.0.12.2`.

**Résultat attendu :** être capable de mettre en place une redondance de niveau routage à l'aide de routes statiques flottantes bidirectionnelles.

**Suite : [lab 05](lab-05-avance-depannage-routage-statique.md).**
