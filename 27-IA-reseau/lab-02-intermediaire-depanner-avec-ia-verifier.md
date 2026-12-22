# Lab 02 — Dépanner avec une IA, puis vérifier

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

**Niveau : Intermédiaire**

## Objectif

Utiliser un assistant d'IA comme un collègue qui propose des pistes : lui donner un contexte précis, puis **tester chaque piste sur la maquette** avant de la croire.

## Scénario professionnel

Vous êtes administrateur réseau de garde et recevez un ticket signalant une perte de connectivité entre PC-1 et `203.0.113.10` (PC-3) à travers la chaîne R1–R2–R3. Vous décidez d'utiliser un assistant d'IA générative pour accélérer votre recherche d'hypothèses, sans jamais exécuter aveuglément une commande non vérifiée.

Votre mission consiste à :

1. Collecter les faits en lecture seule (`ping`, `trace`, `show`) et assainir les sorties si nécessaire.
2. Rédiger un prompt structuré demandant des causes probables et des commandes `show` uniquement.
3. Évaluer chaque piste de l'IA sur la maquette et renseigner la grille de vérification.
4. Appliquer uniquement la correction confirmée par vos observations, puis prouver le rétablissement.

## Matériel

La maquette du [lab Ping 05](../01-Ping-ICMP/lab-05-avance-depannage-connectivite.md), avec la **panne 3** appliquée (R3 sans route de retour vers `192.0.2.0/24`). Tu l'as déjà résolue : ici, tu fais comme si tu ne connaissais pas la cause.

## Manipulation

### 1. Rassembler les faits (lecture seule)

Depuis PC-1 et les routeurs, relève :

```text
PC-1> ping 203.0.113.10 -c 3
PC-1> trace 203.0.113.10
R1# show ip route
R2# show ip route
R3# show ip interface brief
```

Nettoie les sorties comme au [lab 01](lab-01-junior-nettoyer-sortie.md) si elles contiennent des secrets.

### 2. Écrire un prompt structuré

Un bon prompt donne le **contexte**, le **symptôme**, les **faits** et le **format attendu** :

```text
Contexte : maquette de laboratoire, trois routeurs Cisco IOSv en chaîne
(R1 - R2 - R3), PC-1 côté R1, PC-3 côté R3, routes statiques.

Symptôme : le ping de PC-1 vers 203.0.113.10 échoue.

Ce que j'ai déjà observé :
- trace depuis PC-1 : 192.0.2.1, 10.0.12.2, 10.0.23.2, puis des étoiles.
- [colle ici les sorties de show ip route, nettoyées]

Ce que je te demande : propose les causes possibles, de la plus probable
à la moins probable. Pour chaque cause, donne UNE commande de lecture
seule (show) qui permet de la confirmer. Ne propose aucune commande de
configuration pour l'instant.
```

La dernière phrase compte : on demande des **commandes de lecture seule** d'abord.

### 3. Vérifier chaque réponse

Pour chaque piste de l'IA, remplis cette grille :

| Piste de l'IA | Commande proposée | La commande existe ? | Lecture seule ? | Résultat sur la maquette | Confirmée ? |
|---|---|---|---|---|---|
| | | | | | |

Règles :

1. **La commande existe-t-elle ?** Tape-la, ou fais `?` : une IA peut inventer une commande plausible. Si IOS répond `Invalid input`, la piste est à écarter ou à reformuler.
2. **Est-elle en lecture seule ?** Une commande `show` ne change rien. Une commande qui commence par `no`, `shutdown`, `clear`, `reload` ou `erase` modifie l'équipement : **ne l'exécute pas** sans l'avoir comprise.
3. **Le résultat confirme-t-il la piste ?** Compare la sortie avec ce que l'IA annonçait.

### 4. Demander la correction, seulement après confirmation

Quand une cause est **confirmée** (ici : R3 n'a pas de route vers `192.0.2.0/24`), demande :

```text
Cause confirmée : R3 n'a pas de route vers 192.0.2.0/24 (show ip route
sur R3 le confirme). Propose la commande de configuration pour la corriger
et la commande qui prouve que c'est réparé.
```

Relis la commande proposée, **compare avec ce que tu sais** (`ip route 192.0.2.0 255.255.255.0 10.0.23.1`), puis applique-la.

### 5. Prouver

Rejoue `ping` et `trace` depuis PC-1. Le problème est réparé **quand les tests le montrent**, pas quand l'IA l'affirme.

## Ce qu'il faut savoir repérer

| Défaut d'une réponse d'IA | Comment le détecter |
|---|---|
| Commande inventée | `Invalid input detected` sur l'équipement |
| Mauvaise syntaxe d'une autre version d'IOS | La commande est refusée ou fait autre chose |
| Cause plausible mais fausse | `show` ne confirme pas la piste |
| Commande dangereuse | Elle contient `no`, `shutdown`, `reload`, `erase`, `clear` |
| Réponse trop sûre d'elle | Elle ne cite aucune commande de vérification |

## IA prédictive : ce que ce lab ne montre pas

Ici, l'IA est **générative** : elle produit une explication à partir d'un texte. Une IA **prédictive** travaille sur des données chiffrées (débit, erreurs, température) pour annoncer un problème **avant** qu'il arrive, par exemple un lien qui va saturer. Elle se nourrit de télémétrie comme celle des labs SNMP.

## À retenir

L'IA accélère le diagnostic, elle ne le remplace pas : **hypothèse, test sur l'équipement, preuve**. La responsabilité de ce qui est tapé sur l'équipement reste la tienne.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| La panne n'est pas reproductible | Refais la panne 3 du lab Ping 05 : `no ip route 192.0.2.0 255.255.255.0 10.0.23.1` sur R3. |
| L'IA répond de façon vague | Ajoute les sorties exactes et précise le format attendu. |
