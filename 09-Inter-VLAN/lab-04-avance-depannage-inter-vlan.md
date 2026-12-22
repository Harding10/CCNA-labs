# Lab 04 — Dépanner l'inter-VLAN

<div align="center">
  <img src="https://img.shields.io/badge/LAB-04-2563EB?style=for-the-badge" alt="Lab 04">
  <img src="https://img.shields.io/badge/NIVEAU-AVANC%C3%89-DC2626?style=for-the-badge" alt="Niveau avancé">
  <img src="https://img.shields.io/badge/DOMAINE-INTER-VLAN-7C3AED?style=for-the-badge" alt="Domaine inter-vlan">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 01 (router-on-a-stick), quatre pannes empêchent les VLAN de se parler. Pour chacune : observer le symptôme, trouver la couche en cause (physique, VLAN/trunk, IP), corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes ingénieur support sur le router-on-a-stick reliant PC-1 (VLAN 10) et PC-3 (VLAN 20) via SW1 et R1. Quatre tickets tombent successivement : PC-3 perd sa passerelle ; plus aucune passerelle ne répond ; PC-1 joint `192.0.2.1` mais rien au-delà ; enfin PC-3 reperd sa passerelle malgré R1 correct.

Votre mission consiste à :

1. Tester depuis PC-1 et PC-3 l'accès à leur propre passerelle.
2. Vérifier `show ip interface brief` sur R1 et `show interfaces trunk` sur SW1.
3. Contrôler l'adressage et la passerelle des PC avec `show ip`.
4. Corriger chaque panne et prouver le retour du ping inter-VLAN.

## Topologie

Celle du [lab 01](lab-01-intermediaire-router-on-a-stick.md) : PC-1 (VLAN 10), PC-3 (VLAN 20), SW1, R1.

## Prérequis

Le lab 01 fonctionne : PC-1 pingue PC-3. Applique **une panne à la fois**, puis remets l'état d'origine.

## Méthode

1. Chaque PC joint-il **sa** passerelle ? Si non, le problème est local à ce VLAN.
2. Si les deux passerelles répondent, vérifie les passerelles configurées sur les PC.
3. Sur R1 : `show ip interface brief`. Sur SW1 : `show interfaces trunk`.

---

## Panne 1

Sur R1 :

```text
configure terminal
interface FastEthernet0/0.20
 encapsulation dot1Q 30
end
```

**Symptôme.** PC-1 joint sa passerelle, PC-3 ne joint plus la sienne.
**À trouver :** le tag de la sous-interface comparé au VLAN réel de PC-3.

## Panne 2

Sur R1 :

```text
configure terminal
interface FastEthernet0/0
 shutdown
end
```

**Symptôme.** Plus aucune passerelle ne répond, ni dans le VLAN 10 ni dans le VLAN 20.
**À trouver :** l'état des sous-interfaces dans `show ip interface brief`.

## Panne 3

Sur PC-1 :

```text
PC-1> ip 192.0.2.10/24 198.51.100.1
```

**Symptôme.** PC-1 ne joint plus rien d'extérieur à son réseau. Le ping de sa propre passerelle `192.0.2.1` marche encore.
**À trouver :** ce qui est faux dans `show ip` sur PC-1.

## Panne 4

Sur SW1 :

```text
configure terminal
interface Ethernet0/0
 switchport trunk allowed vlan 10
end
```

**Symptôme.** Même effet que la panne 1 : PC-3 ne joint plus sa passerelle, alors que la sous-interface de R1 est correcte.
**À trouver :** la commande sur SW1 qui montre la cause.

---

## Solutions

### Panne 1

**Cause.** La sous-interface `f0/0.20` attend le tag 30, alors que PC-3 est dans le VLAN 20 : R1 ignore les trames étiquetées 20.
**Preuve.** `show running-config interface FastEthernet0/0.20` affiche `dot1Q 30`.
**Correction.**

```text
configure terminal
interface FastEthernet0/0.20
 encapsulation dot1Q 20
end
```

### Panne 2

**Cause.** L'interface physique est arrêtée : les sous-interfaces dépendent d'elle et tombent avec.
**Preuve.** `show ip interface brief` : `f0/0` est `administratively down`, ses sous-interfaces `down`.
**Correction.**

```text
configure terminal
interface FastEthernet0/0
 no shutdown
end
```

### Panne 3

**Cause.** La passerelle de PC-1 est `198.51.100.1`, une adresse d'un autre réseau que le sien (`192.0.2.0/24`). PC-1 ne peut pas l'atteindre pour lui confier le trafic extérieur.
**Preuve.** `show ip` sur PC-1.
**Correction.** `PC-1> ip 192.0.2.10/24 192.0.2.1`

### Panne 4

**Cause.** Le trunk du switch vers R1 n'autorise plus que le VLAN 10 : les trames du VLAN 20 n'atteignent jamais R1.
**Preuve.** `show interfaces trunk` sur SW1 : « allowed on trunk » ne contient que `10`.
**Correction.**

```text
configure terminal
interface Ethernet0/0
 switchport trunk allowed vlan add 20
end
```

## À retenir

Les pannes 1 et 4 ont le même symptôme avec deux causes différentes (R1 ou SW1). Regarde toujours les deux extrémités du lien.
