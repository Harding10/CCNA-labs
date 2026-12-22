# Lab 02 — Bascule HSRP et suivi d'interface

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-HSRP-VRRP-7C3AED?style=for-the-badge" alt="Domaine hsrp-vrrp">
</div>

**Niveau : Intermédiaire**

## Objectif

Provoquer une panne du routeur actif, voir R2 prendre le relais sans toucher au PC, puis protéger contre une panne **côté sortie** avec le suivi d'une interface (`track`).

## Scénario professionnel

Vous êtes administrateur réseau chargé de valider en conditions réelles la haute disponibilité de la passerelle `192.0.2.1` déployée entre R1 et R2 pour le LAN de PC-1. Avant la mise en production, votre responsable exige la preuve que la bascule fonctionne aussi bien lors d'une panne côté LAN que lors d'une coupure du lien montant R1–R3 (`GigabitEthernet1/0`).

Votre mission consiste à :

1. Simuler la perte de l'interface LAN de R1 et vérifier le passage automatique de R2 à l'état `Active` sans modifier PC-1.
2. Rétablir R1 et confirmer qu'il reprend le rôle actif.
3. Simuler une coupure de `GigabitEthernet1/0` sur R1 et constater que R1 conserve le rôle actif malgré la perte de sa sortie directe.
4. Configurer un objet `track 1` réduisant la priorité de R1 de `20` en cas de panne de `g1/0`, puis valider la bascule vers R2 et le retour nominal.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[Lab 01](lab-01-intermediaire-hsrp.md). Reprends la configuration complète du lab 01 pour SW1, R1, R2, R3 et PC-1.

## Partie 1 — Panne du routeur actif

1. Lance `PC-1> ping 203.0.113.1 -t`.
2. Sur R1 : `interface FastEthernet0/0` puis `shutdown` (le LAN de R1 tombe).
3. Quelques pings se perdent (un à trois), puis les réponses reviennent.
4. Sur R2 : `show standby brief` : R2 est maintenant `Active`.
5. `PC-1> trace 203.0.113.1` : le premier saut est `192.0.2.3` (R2). Le PC n'a rien changé.
6. Sur R1 : `no shutdown`. R1 a la priorité 110 et `preempt` : il reprend le rôle actif après quelques secondes. `show standby brief` le confirme.

## Partie 2 — Panne côté sortie : suivre une interface

Un défaut : si seul le lien **R1–R3** tombe, R1 reste `Active` (son LAN fonctionne) mais n'a plus de chemin vers Internet.

1. Sur R1 : `interface GigabitEthernet1/0` puis `shutdown`.
2. Sur R1 : `show standby brief` : R1 est **toujours Active**. Pourtant, `PC-1> ping 203.0.113.1` fonctionne encore, parce que R1 retrouve le chemin par OSPF via R2 sur le LAN : le trafic prend un détour.
3. Remets `no shutdown`.

Pour que la bascule suive l'état du lien vers l'extérieur, configure le suivi sur **R1** :

```text
configure terminal
track 1 interface GigabitEthernet1/0 line-protocol
interface FastEthernet0/0
 standby 1 track 1 decrement 20
end
write memory
```

Si `g1/0` tombe, la priorité de R1 baisse de 20 : `110 - 20 = 90`, soit moins que les `100` de R2. Avec `preempt` sur R2, R2 devient actif.

### Test

1. Sur R1 : `show standby brief` : priorité `110`, `Active`. `show track 1` : `Up`.
2. Sur R1 : `interface GigabitEthernet1/0` puis `shutdown`.
3. Sur R1 : `show standby brief` : la priorité est maintenant `90`, et R1 est passé en `Standby`. R2 est `Active`.
4. `PC-1> ping 203.0.113.1 -c 3` : succès, via R2 directement.
5. Remets `no shutdown` sur `g1/0` : R1 revient à `110` et reprend le rôle actif.

## À retenir

- Priorité plus haute = actif. `preempt` permet de reprendre le rôle.
- `track` rend HSRP sensible à l'état d'un autre lien (ici la sortie), pas seulement du LAN.
- La valeur de `decrement` doit être assez grande pour faire passer la priorité sous celle du secours.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| R1 ne reprend pas le rôle actif | `standby 1 preempt` est-il configuré sur R1 ? |
| La bascule ne se déclenche pas avec le `track` | `show track 1` : l'objet est-il bien `Down` quand l'interface est arrêtée ? La priorité tombe-t-elle sous celle de R2 ? Et R2 a-t-il `preempt` ? |

**Suite : [lab 03](lab-03-intermediaire-vrrp.md).**
