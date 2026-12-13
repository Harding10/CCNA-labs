**Niveau de difficulté : Junior**

# Lab 04 — Planifier et router un plan IPv4 VLSM

## Parcours

- **Difficulté principale :** Débutant + (après les labs 01–03)
- **Durée principale :** 75 min
- **Extension pratique :** 25 min
- **Prérequis :** adresse IPv4, masque et interface de routeur.

## Mission

À partir de `10.20.0.0/16`, fournissez 50, 25 et 12 adresses d'hôtes à trois LAN et deux adresses à un transit point-à-point. Configurez deux routeurs et démontrez le routage, puis injectez une erreur de masque et diagnostiquez-la.

Matériel : Packet Tracer/GNS3, 3 switches, 3 PC et 2 routeurs. Pour R1, choisissez un modèle avec au moins 3 interfaces Ethernet (par exemple Cisco 2911 dans Packet Tracer); R2 doit en avoir au moins 2. Adaptez les noms de ports si le modèle diffère.

## Plan et topologie

| Segment | Réseau / masque | Hôtes utilisables | Broadcast |
|---|---|---|---|
| LAN-50 | `10.20.0.0/26` — `255.255.255.192` | `.1`–`.62` | `.63` |
| LAN-25 | `10.20.0.64/27` — `255.255.255.224` | `.65`–`.94` | `.95` |
| LAN-12 | `10.20.0.96/28` — `255.255.255.240` | `.97`–`.110` | `.111` |
| Transit R1–R2 | `10.20.0.112/30` — `255.255.255.252` | `.113`–`.114` | `.115` |

```text
PC50 .10/26 ─ SW50 ─ R1 G0/0 .1
PC25 .70/27 ─ SW25 ─ R1 G0/1 .65
                         R1 G0/2 .113 ─── .114 G0/0 R2
                                                G0/1 .97 ─ SW12 ─ PC12 .100/28
```

Les autres adresses de PC utilisent la passerelle indiquée dans le plan.

## Configuration Cisco et tests

Sur R1 :

```text
enable
configure terminal
interface GigabitEthernet0/0
 description LAN-50
 ip address 10.20.0.1 255.255.255.192
 no shutdown
interface GigabitEthernet0/1
 description LAN-25
 ip address 10.20.0.65 255.255.255.224
 no shutdown
interface GigabitEthernet0/2
 description TRANSIT-R2
 ip address 10.20.0.113 255.255.255.252
 no shutdown
ip route 10.20.0.96 255.255.255.240 10.20.0.114
end
show ip interface brief
show ip route
```

Sur R2 :

```text
enable
configure terminal
interface GigabitEthernet0/0
 description TRANSIT-R1
 ip address 10.20.0.114 255.255.255.252
 no shutdown
interface GigabitEthernet0/1
 description LAN-12
 ip address 10.20.0.97 255.255.255.240
 no shutdown
ip route 10.20.0.0 255.255.255.192 10.20.0.113
ip route 10.20.0.64 255.255.255.224 10.20.0.113
end
show ip interface brief
show ip route
```

Dans Packet Tracer, affectez aux PC `.10/26` passerelle `.1`, `.70/27` passerelle `.65`, `.100/28` passerelle `.97`. Testez dans cet ordre : PC vers sa passerelle, puis PC50 vers PC25, puis PC12. Affichez `show arp` et `show ip route`. Les noms des interfaces varient selon le routeur ; corrigez-les d'après `show ip interface brief`.

## Panne et correction

Sur PC50, remplacez temporairement le masque `/26` par `/24`, gardez `10.20.0.10` et pingez PC25 (`10.20.0.70`). Le PC50 croit que `.70` est directement raccordé et tente d'en obtenir le MAC localement au lieu d'envoyer le trafic à R1; le ping échoue dans cette topologie. Restaurez `/26`, videz l'ARP ou attendez son expiration, et vérifiez que le ping reprend. Si le ping de passerelle échoue, examinez d'abord lien, VLAN, adresse/masque et état `up/up`; si la passerelle répond mais pas PC12, vérifiez routes statiques et route retour.

## Extension pratique — réallouer le bloc

Ajoutez un LAN de 100 hôtes dans le plan, choisissez le plus petit préfixe possible et vérifiez ses limites sans chevaucher les blocs existants. Une correction valide est `10.20.0.128/25` (masque `255.255.255.128`), hôtes `.129`–`.254`, broadcast `.255`; il ne chevauche pas le transit qui finit en `.115`. N'affectez aucune adresse du réseau de lab avant d'avoir vérifié le nouveau plan. Réservez le résultat pour un lab suivant.

## À rendre

Table VLSM, schéma/ports, configurations des deux routeurs, pings avant/après la panne de masque et sorties de route.

## Atelier pratique GNS3 — Lab 04 — Planifier et router un plan IPv4 VLSM

**Scénario :** Une petite agence doit mettre en service ses trois LAN de 50, 25 et 12 hôtes et vérifier qu’un masque erroné casse la communication attendue.

### Topologie et mise en place

1. Reproduisez le schéma donné plus haut : R1 avec trois liens LAN/transit, R2 avec transit et LAN-12; reliez chaque LAN par son switch à un VPCS. Dans IOSv adaptez le nombre de ports disponibles (un switch VLAN par LAN est possible).
2. Appliquez le plan de la page : PC50 `.10/26`, PC25 `.70/27`, PC12 `.100/28`; passerelles respectives `.1`, `.65`, `.97`. Transit R1–R2=`10.20.0.112/30` (.113/.114).

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 10.20.0.1 255.255.255.192
R1(config-if)# no shutdown
R1(config)# interface gi0/1
R1(config-if)# ip address 10.20.0.65 255.255.255.224
R1(config-if)# no shutdown
R1(config)# interface gi0/2
R1(config-if)# ip address 10.20.0.113 255.255.255.252
R1(config-if)# no shutdown
R1(config)# ip route 10.20.0.96 255.255.255.240 10.20.0.114
R2(config)# interface gi0/0
R2(config-if)# ip address 10.20.0.114 255.255.255.252
R2(config-if)# no shutdown
R2(config)# interface gi0/1
R2(config-if)# ip address 10.20.0.97 255.255.255.240
R2(config-if)# no shutdown
R2(config)# ip route 10.20.0.0 255.255.255.192 10.20.0.113
R2(config)# ip route 10.20.0.64 255.255.255.224 10.20.0.113
```

VPCS : `PC50> ip 10.20.0.10/26 10.20.0.1`; `PC25> ip 10.20.0.70/27 10.20.0.65`; `PC12> ip 10.20.0.100/28 10.20.0.97`. `show ip route` doit afficher les réseaux connectés/statique; testez chaque passerelle puis les pings inter-LAN.

### Dépannage et remise à zéro

Si une passerelle ne répond, vérifiez masque, adresse d’interface, port/VLAN et `show ip interface brief`; si LAN-12 seul est injoignable, vérifiez les deux routes statiques et le transit. Remettez le masque `/26` après l’erreur contrôlée de la page et restaurez les configs/projet à la fin.
