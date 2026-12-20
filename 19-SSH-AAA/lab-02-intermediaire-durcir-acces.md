# Lab 02 — Durcir l'accès d'administration

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SSH-AAA-7C3AED?style=for-the-badge" alt="Domaine ssh-aaa">
</div>

**Niveau : Intermédiaire**

## Objectif

Rendre l'accès à R1 plus difficile à forcer : mots de passe chiffrés, verrouillage après des échecs, délai de session, bannière, et seul le poste d'administration autorisé à se connecter.

## Topologie

La maquette commune du [README](README.md). R2 est l'administrateur, R3 un poste non autorisé.

## Prérequis

[Lab 01](lab-01-junior-ssh-comptes-locaux.md). Reprends sa configuration complète (SW1, R1, R2, R3).

## Configuration

Sur **R1** :

```text
configure terminal
enable secret Lab-Enable-2026
service password-encryption
security passwords min-length 10
login block-for 60 attempts 3 within 30
login on-failure log
login on-success log
banner login #Acces reserve aux administrateurs. Toute connexion est journalisee.#
ip access-list standard VTY-ADMIN
 permit host 192.0.2.2
exit
line vty 0 4
 access-class VTY-ADMIN in
 exec-timeout 5 0
 login local
 transport input ssh
line console 0
 exec-timeout 5 0
 logging synchronous
end
write memory
```

| Commande | Effet |
|---|---|
| `enable secret` | Mot de passe du mode privilégié, haché |
| `service password-encryption` | Chiffre (faiblement) les mots de passe restés en clair dans la configuration |
| `security passwords min-length 10` | Refuse les mots de passe trop courts |
| `login block-for 60 attempts 3 within 30` | 3 échecs en 30 s : plus aucune connexion pendant 60 s |
| `login on-failure log` | Journalise les échecs |
| `access-class VTY-ADMIN in` | Seul `192.0.2.2` peut ouvrir une session |
| `exec-timeout 5 0` | Ferme une session inactive après 5 minutes |

## Vérification

1. Sur R2 : `ssh -l admin 192.0.2.1`. La bannière s'affiche, le mot de passe est demandé, la session s'ouvre.
2. Sur R3 : `ssh -l admin 192.0.2.1`. **Refusé**, même avec le bon mot de passe : l'adresse de R3 n'est pas dans l'ACL.
3. Sur R1 : `show access-lists VTY-ADMIN`. Le compteur de la ligne `permit` a augmenté après la connexion de R2.
4. Sur R1 : `show running-config | include secret`. `enable secret` et `username admin` apparaissent hachés, jamais en clair.
5. Sur R2 : trois essais de connexion SSH avec un mauvais mot de passe. Le quatrième essai est refusé tout de suite : R1 est en « mode silencieux ». Sur R1 : `show login` indique `quiet-mode` et le temps restant. Attends 60 secondes.
6. Sur R1 : `show logging | include login` : les échecs et les réussites sont journalisés.

## À retenir

Un accès d'administration se protège en couches : le chiffrement (SSH), l'identité (compte nommé), la source (ACL sur les lignes), le débit des essais (`login block-for`) et la durée des sessions.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| R2 est aussi refusé | `show access-lists VTY-ADMIN` : l'adresse de R2 (`192.0.2.2`) est-elle exacte ? |
| Tu es verrouillé par le mode silencieux | Attends la fin du délai (`show login`) ; une connexion console n'est pas concernée. |
| `security passwords min-length` refuse un mot de passe | Il est trop court : `Lab-Admin-2026` fait 14 caractères, c'est correct. |

**Suite : [lab 03](lab-03-intermediaire-aaa-local.md).**
