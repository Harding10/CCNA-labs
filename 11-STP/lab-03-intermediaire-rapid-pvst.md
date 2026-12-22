# Lab 03 — Rapid PVST+ : mesurer la convergence

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-STP-7C3AED?style=for-the-badge" alt="Domaine stp">
</div>

**Niveau : Intermédiaire**

## Objectif

Mesurer combien de temps le réseau est coupé quand un lien tombe, avec STP classique puis avec Rapid PVST+.

## Scénario professionnel

Vous êtes administrateur réseau dans une entreprise dont les services tolèrent mal les coupures de plusieurs dizaines de secondes. Sur la topologie SW1–SW2–SW3 (VLAN 10 et 20), PVST+ est encore actif. Avant de déployer Rapid PVST+ (802.1w) partout, vous devez mesurer le gain de convergence entre PC-2 et PC-1.

Votre mission consiste à :

1. Vérifier le mode `pvst` sur SW3 et repérer le port `Root FWD` du VLAN 10.
2. Chronométrer la perte d'un ping continu (`PC-2` vers `PC-1`) après coupure de ce lien.
3. Passer SW1, SW2 et SW3 en `spanning-tree mode rapid-pvst`.
4. Répéter le test et comparer les deux temps de coupure.

## Topologie

La maquette commune du [README](README.md).

## Prérequis

[Lab 02](lab-02-intermediaire-root-bridge.md). Reprends la configuration du lab 02 : trois switches, les priorités des VLAN 10 et 20.

## Manipulation

### Mesure 1 — STP classique (PVST+)

1. Sur SW3 : `show spanning-tree summary`. La première ligne indique le mode, `pvst`.
2. Sur PC-2 : `ping 192.0.2.10 -t` (envoi continu vers PC-1).
3. Sur SW3 : `show spanning-tree vlan 10` : repère le port **Root** (`Root FWD`). C'est celui que tu vas couper.
4. Sur le switch en face de ce port, ou sur SW3, fais `shutdown` sur ce lien.
5. Note le temps pendant lequel les pings échouent. Avec PVST+, il faut compter jusqu'à environ 30 à 50 secondes.
6. Arrête le ping (`Ctrl+C`), remets le lien avec `no shutdown`, attends la stabilisation.

### Mesure 2 — Rapid PVST+

Sur **SW1, SW2 et SW3** :

```text
configure terminal
spanning-tree mode rapid-pvst
end
write memory
```

Refais exactement les étapes 2 à 6. La coupure tombe à une à deux secondes, parfois à peine un ping perdu.

## Vérification

1. Sur chaque switch : `show spanning-tree summary` indique `Switch is in rapid-pvst mode`.
2. `show spanning-tree vlan 10` : les rôles s'appellent toujours `Root`, `Desg` et `Altn`. Un port `Altn` reste affiché `BLK` (il ne transmet pas), mais il bascule en quelques instants quand le chemin actif tombe.
3. Compare tes deux mesures dans ce tableau :

| Mode | Pings perdus | Temps de coupure estimé |
|---|---|---|
| PVST+ | | |
| Rapid PVST+ | | |

## À retenir

Rapid PVST+ (802.1w) négocie les rôles entre voisins au lieu d'attendre des minuteurs. Il est compatible avec le STP classique, mais un seul switch resté en PVST+ ralentit les liens qu'il touche. C'est le mode à utiliser sur un réseau actuel.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Aucune différence entre les deux mesures | Les trois switches sont-ils bien en `rapid-pvst` ? Un seul en PVST+ suffit à ralentir. |
| Le ping ne se coupe jamais | Tu as coupé un lien bloqué, pas le lien actif : choisis le port `Root`. |

**Suite : [lab 04](lab-04-intermediaire-portfast-bpdu-guard.md).**
