# Lab 02 — Vérifier l'intégrité d'un fichier

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SFTP-SCP-7C3AED?style=for-the-badge" alt="Domaine sftp-scp">
</div>

**Niveau : Intermédiaire**

## Objectif

Après avoir transféré un fichier, prouver qu'il est identique à l'original en comparant sa somme de contrôle MD5. Le même contrôle sert à vérifier une image d'IOS avant de l'installer.

## Scénario professionnel

Vous êtes administrateur réseau et vous venez de déployer le transfert chiffré SCP entre R1 (`192.0.2.1/24`) et R2 (`192.0.2.2/24`).

Pour répondre aux exigences d'exploitation — qu'il s'agisse d'archiver une sauvegarde ou de préparer une mise à jour IOS — votre équipe doit prouver qu'un fichier transféré n'a subi aucune altération en comparant son empreinte MD5 avant et après copie.

Votre mission consiste à :

1. Enregistrer la configuration de R1 dans sa flash et calculer son empreinte MD5 d'origine.
2. Transférer ce fichier vers la flash de R2 via SCP.
3. Calculer l'empreinte MD5 sur R2 et valider l'identité exacte avec la valeur de référence.
4. Vérifier l'impact d'une modification mineure de configuration sur l'empreinte et contrôler l'espace disponible sur les systèmes de fichiers.

## Topologie

Celle du [lab 01](lab-01-intermediaire-scp-sauvegarde.md) : R1, R2, SW1.

## Prérequis

[Lab 01](lab-01-intermediaire-scp-sauvegarde.md). Reprends sa configuration complète (SW1, R1, R2 avec le serveur SCP).

## Manipulation

### 1. Créer le fichier d'origine sur R1

```text
copy running-config flash:R1-sauvegarde.cfg
```

Valide le nom par Entrée. Puis :

```text
verify /md5 flash:R1-sauvegarde.cfg
```

R1 calcule et affiche une empreinte de 32 caractères hexadécimaux. Note-la.

### 2. Transférer vers R2

```text
copy flash:R1-sauvegarde.cfg scp://admin@192.0.2.2/flash:R1-sauvegarde.cfg
```

(mot de passe `Lab-Admin-2026`).

### 3. Calculer l'empreinte sur R2

Sur R2 :

```text
verify /md5 flash:R1-sauvegarde.cfg
```

## Vérification

1. Les deux empreintes sont **identiques** : le fichier n'a subi aucune altération pendant le transfert.
2. Modifie la configuration de R1 (par exemple `banner motd #Test#`), refais l'étape 1 sous un autre nom, `R1-sauvegarde-2.cfg`. Son empreinte est **différente** : un seul caractère changé suffit à changer tout le résultat.
3. `verify /md5 flash:R1-sauvegarde.cfg <empreinte-attendue>` : en ajoutant l'empreinte à comparer, IOS répond `Verified` si elle correspond. C'est ce qu'on fait avec la valeur publiée par un éditeur.
4. Sur R1 : `show file systems`. Les systèmes de fichiers disponibles (`flash:`, `nvram:`, `system:`), leur taille et l'espace libre.
5. Sur R1 : `dir flash:`. Les fichiers, leur taille et leur date.

## À retenir

- L'empreinte MD5 est une « photographie » du fichier : identique si le fichier est identique, radicalement différente si un seul octet change.
- Avant d'installer une image d'IOS, on compare toujours son empreinte avec celle publiée par Cisco : cela détecte un téléchargement corrompu.
- MD5 vérifie l'intégrité, pas l'authenticité : le chiffrement du transfert (SCP) protège contre l'espionnage, l'empreinte contre l'altération.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `verify /md5` est inconnu | Ton image IOS ne l'a pas : essaie `verify flash:fichier`. |
| Les empreintes sont différentes | Les deux fichiers sont-ils bien les mêmes ? Le transfert a-t-il fini sans erreur ? |
| Plus d'espace dans la flash | `show file systems`, puis `delete flash:fichier` pour faire de la place. |
