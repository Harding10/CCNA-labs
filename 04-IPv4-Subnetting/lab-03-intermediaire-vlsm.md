# Lab 03 — VLSM : des sous-réseaux de tailles différentes

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV4-7C3AED?style=for-the-badge" alt="Domaine ipv4">
</div>

**Niveau : Intermédiaire**

## Objectif

Découper `198.51.100.0/24` en réseaux adaptés à des besoins différents (100, 50 et 25 machines) plus deux liaisons entre routeurs, puis configurer et tester le tout sur 3 routeurs.

## Scénario professionnel

Vous êtes administrateur réseau dans une entreprise disposant uniquement du bloc `198.51.100.0/24` pour adresser trois sites reliés en série (`R1`, `R2` et `R3`) : le LAN A compte 100 machines, le LAN B 50 machines et le LAN C 25 machines, sans oublier les deux liaisons point à point entre routeurs. Un découpage fixe en `/26` serait insuffisant : vous devez déployer un plan VLSM.

Votre mission consiste à :

1. Vérifier l'allocation VLSM du plus grand besoin au plus petit (`/25`, `/26`, `/27` et deux `/30`).
2. Configurer les interfaces loopback, les liaisons inter-routeurs et les routes statiques sur `R1`, `R2` et `R3`.
3. Contrôler les masques dans `show ip route connected` et `show ip route static`.
4. Valider la connectivité de bout en bout entre `Loopback10` et `Loopback30` à l'aide de `ping` et `traceroute` avec option `source`.

## Le plan

On commence par le plus grand besoin pour que les blocs restent alignés.

| Réseau | Besoin | Masque | Adresse du réseau | Plage utilisable | Diffusion |
|---|---|---|---|---|---|
| LAN A (R1) | 100 machines | `/25` (126 utilisables) | `198.51.100.0` | `.1` à `.126` | `.127` |
| LAN B (R2) | 50 machines | `/26` (62) | `198.51.100.128` | `.129` à `.190` | `.191` |
| LAN C (R3) | 25 machines | `/27` (30) | `198.51.100.192` | `.193` à `.222` | `.223` |
| Liaison R1-R2 | 2 routeurs | `/30` | `198.51.100.224` | `.225` à `.226` | `.227` |
| Liaison R2-R3 | 2 routeurs | `/30` | `198.51.100.228` | `.229` à `.230` | `.231` |

Total utilisé : 232 adresses sur 256. Avec des `/26` partout, il aurait fallu 5 blocs de 64 : le `/24` n'aurait pas suffi.

## Topologie

Les LAN sont représentés par des interfaces loopback.

```text
R1 (Lo10) ──(f0/0)──── (f0/0) R2 (Lo20) (g1/0) ──── (f0/0) R3 (Lo30)
```

| Équipement | Interface | Adresse |
|---|---|---|
| R1 | Loopback10 | `198.51.100.1/25` |
| R1 | f0/0 | `198.51.100.225/30` |
| R2 | f0/0 | `198.51.100.226/30` |
| R2 | g1/0 | `198.51.100.229/30` |
| R2 | Loopback20 | `198.51.100.129/26` |
| R3 | f0/0 | `198.51.100.230/30` |
| R3 | Loopback30 | `198.51.100.193/27` |

## Prérequis

[Lab 02](lab-02-junior-decouper-en-26.md). Les routes statiques sont données ; elles sont expliquées dans le dossier Routage statique.

## Configuration

### R1

```text
enable
configure terminal
hostname R1
interface Loopback10
 description LAN-A
 ip address 198.51.100.1 255.255.255.128
exit
interface FastEthernet0/0
 description VERS-R2
 ip address 198.51.100.225 255.255.255.252
 no shutdown
exit
ip route 198.51.100.128 255.255.255.192 198.51.100.226
ip route 198.51.100.192 255.255.255.224 198.51.100.226
ip route 198.51.100.228 255.255.255.252 198.51.100.226
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
interface Loopback20
 description LAN-B
 ip address 198.51.100.129 255.255.255.192
exit
interface FastEthernet0/0
 description VERS-R1
 ip address 198.51.100.226 255.255.255.252
 no shutdown
exit
interface GigabitEthernet1/0
 description VERS-R3
 ip address 198.51.100.229 255.255.255.252
 no shutdown
exit
ip route 198.51.100.0 255.255.255.128 198.51.100.225
ip route 198.51.100.192 255.255.255.224 198.51.100.230
end
write memory
```

### R3

```text
enable
configure terminal
hostname R3
interface Loopback30
 description LAN-C
 ip address 198.51.100.193 255.255.255.224
exit
interface FastEthernet0/0
 description VERS-R2
 ip address 198.51.100.230 255.255.255.252
 no shutdown
exit
ip route 198.51.100.0 255.255.255.128 198.51.100.229
ip route 198.51.100.128 255.255.255.192 198.51.100.229
ip route 198.51.100.224 255.255.255.252 198.51.100.229
end
write memory
```

## Vérification

1. `show ip route connected` sur chaque routeur : les masques `/25`, `/26`, `/27` et `/30` apparaissent tels que dans le plan.
2. Sur R1 : `ping 198.51.100.226` et `ping 198.51.100.129`. Réponses.
3. Sur R1 : `ping 198.51.100.193 source Loopback10`. Réponse : le LAN A joint le LAN C en traversant R2.
4. Sur R3 : `ping 198.51.100.1 source Loopback30`. Réponse dans l'autre sens.
5. Sur R1 : `traceroute 198.51.100.193 source Loopback10` : `198.51.100.226`, puis `198.51.100.230`.
6. Sur R2 : `show ip route static`. Les deux routes statiques sont listées avec leur masque exact.

## Exercice

Quelle est l'adresse de diffusion du LAN B ? (`198.51.100.191`) Combien de machines peut-on encore ajouter au LAN C ? (30 utilisables, moins `198.51.100.193` déjà prise par R3, soit 29.)

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Un ping de R1 vers un LAN échoue | `show ip route` : le réseau est-il dans la table de R1 avec le bon masque ? Une route avec un mauvais masque ne correspond à rien. |
| Le ping marche sans `source` mais pas avec | Il manque une route de retour vers le réseau source sur le routeur d'en face. |
| Le message `Inconsistent address and mask` en tapant une route | L'adresse de destination n'est pas l'adresse du réseau : `198.51.100.130` avec le masque `255.255.255.192` est refusée, il faut écrire `198.51.100.128`. |

**Suite : [lab 04](lab-04-avance-plan-adressage-defectueux.md).**
