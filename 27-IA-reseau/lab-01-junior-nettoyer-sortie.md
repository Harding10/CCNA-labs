# Lab 01 — Préparer une sortie avant de la confier à une IA

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

**Niveau : Junior**

## Objectif

Une configuration de routeur contient des secrets. Avant de la copier dans un assistant d'IA, tu les retires, puis tu **prouves** qu'il n'en reste aucun.

## Scénario professionnel

Vous êtes technicien réseau junior et vous souhaitez soumettre un extrait de configuration de R1 à un assistant d'IA externe pour analyser un dysfonctionnement. La politique de sécurité de l'entreprise interdit formellement la fuite de mots de passe, clés VPN, communautés SNMP ou informations client hors du réseau interne.

Votre mission consiste à :

1. Repérer tous les éléments sensibles présents dans `r1-brut.txt` (secrets, clés, communautés, descriptions).
2. Masquer automatiquement ces valeurs avec `sed` pour produire `r1-propre.txt` tout en conservant la structure réseau.
3. Vérifier par recherche (`grep`) qu'aucune valeur confidentielle ne subsiste dans le fichier nettoyé.
4. Relire intégralement `r1-propre.txt` à l'œil afin d'assurer un contrôle humain final.

## Matériel

Un fichier texte. Tu peux utiliser la configuration d'un de tes labs (par exemple R1 du [lab SSH 02](../19-SSH-AAA/lab-02-intermediaire-durcir-acces.md)) ou l'exemple ci-dessous.

Enregistre cet exemple dans un fichier `r1-brut.txt` :

```text
hostname R1
!
enable secret 5 $1$abcd$EXEMPLEDEHASH1234567890
!
username admin privilege 15 secret 5 $1$wxyz$AUTREHASH0987654321
!
interface FastEthernet0/0
 description LIEN-CLIENT-DUPONT
 ip address 203.0.113.2 255.255.255.0
!
snmp-server community Lab-Lecture-2026 RO
snmp-server host 192.0.2.50 version 2c Lab-Trap-2026
!
crypto isakmp key Lab-Psk-2026 address 198.51.100.6
!
radius server LAB-RADIUS
 address ipv4 192.0.2.50 auth-port 1812 acct-port 1813
 key Lab-Radius-2026
!
line vty 0 4
 password Lab-Vty-2026
 login
```

## Ce qu'il faut retirer ou masquer

| À retirer | Pourquoi | Exemple ci-dessus |
|---|---|---|
| Mots de passe et empreintes | Permettent l'accès à l'équipement | `enable secret`, `username ... secret`, `password` |
| Communautés SNMP | Donnent accès en lecture à l'équipement | `snmp-server community`, clé de `snmp-server host` |
| Clés VPN et RADIUS | Permettent de se faire passer pour un site ou un serveur | `crypto isakmp key`, `key` de `radius server` |
| Noms de clients, descriptions internes | Informations confidentielles | `description LIEN-CLIENT-DUPONT` |
| Adresses publiques réelles | Identifient une organisation | `203.0.113.2` (ici une adresse de documentation) |

## Manipulation

### 1. Masquer automatiquement

Dans un terminal Linux :

```text
sed -E \
  -e 's/(secret|password) [0-9] .*/\1 <RETIRE>/' \
  -e 's/(password) [^<].*/\1 <RETIRE>/' \
  -e 's/(snmp-server community) \S+/\1 <RETIRE>/' \
  -e 's/(snmp-server host .* version 2c) \S+/\1 <RETIRE>/' \
  -e 's/(crypto isakmp key) \S+/\1 <RETIRE>/' \
  -e 's/^( key) .*/\1 <RETIRE>/' \
  -e 's/(description) .*/\1 <RETIRE>/' \
  r1-brut.txt > r1-propre.txt
```

### 2. Vérifier qu'aucun secret ne reste

```text
grep -Ei 'secret|password|community|isakmp key|^ key|Lab-' r1-propre.txt
```

Les seules lignes qui doivent apparaître contiennent `<RETIRE>`. Toute ligne avec un vrai mot de passe est une fuite : corrige la règle `sed` et recommence.

### 3. Relire à l'œil

Ouvre `r1-propre.txt` et relis-le en entier : une expression régulière oublie toujours quelque chose (un nom de client dans un `banner`, une adresse e-mail…). **Le contrôle humain est obligatoire.**

## Vérification

- `r1-propre.txt` ne contient ni `Lab-`, ni `$1$`, ni `DUPONT`.
- Il contient encore tout ce qui sert au dépannage : interfaces, adresses IP (documentation), structure des lignes.
- Tu sais expliquer pourquoi chaque ligne retirée l'a été.

## À retenir

- Ce qu'on envoie à un service d'IA quitte ton réseau. Traite-le comme un e-mail à un inconnu.
- Garde la **structure** (pour que l'IA puisse t'aider) et retire les **valeurs sensibles**.
- Une règle automatique est un filet, pas une garantie : relis toujours.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `grep` trouve encore des secrets | La règle `sed` ne couvre pas cette ligne : ajoute-en une. |
| Le fichier propre est vide | Le nom du fichier source et la redirection `>`. |

**Suite : [lab 02](lab-02-intermediaire-depanner-avec-ia-verifier.md).**
