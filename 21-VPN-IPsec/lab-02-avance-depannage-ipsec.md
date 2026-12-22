# Lab 02 — Dépanner un VPN IPsec

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-VPN-IPSEC-7C3AED?style=for-the-badge" alt="Domaine vpn-ipsec">
</div>

**Niveau : Avancé**

## Objectif

Sur la maquette du lab 01, quatre pannes empêchent le tunnel de monter. Pour chacune : observer, trouver **dans quelle phase** ça échoue, corriger, prouver. Les solutions sont à la fin.

## Scénario professionnel

Vous êtes ingénieur réseau d'astreinte pour le tunnel IPsec site à site reliant le site A (`192.0.2.0/24`, R1) et le site B (`203.0.113.0/24`, R2) via l'opérateur R3.

Quatre incidents indépendants interrompent la liaison inter-sites : tantôt aucune négociation ne démarre, tantôt la phase 1 s'établit sans qu'aucun paquet applicatif ne soit chiffré. Vous devez diagnostiquer méthodiquement chaque ticket sans recréer le tunnel complet.

Votre mission consiste à :

1. Reproduire chaque incident isolément sur la base fonctionnelle du lab 01 et réinitialiser les SA entre les tests.
2. Identifier avec `show crypto isakmp sa`, `show crypto ipsec sa`, `show crypto map` et les commandes `debug` la phase défaillante.
3. Corriger la cause racine sur l'équipement concerné.
4. Prouver le retour du chiffrement et de la connectivité entre `Loopback1` de R1 et `203.0.113.1`.

## Topologie

La maquette commune du [README](README.md) avec la configuration du [lab 01](lab-01-intermediaire-vpn-ipsec-site-a-site.md) : R1, R3 (fournisseur d'accès), R2.

## Prérequis

Le lab 01 fonctionne : `ping 203.0.113.1 source Loopback1` répond depuis R1 et `show crypto isakmp sa` affiche `QM_IDLE`. Applique **une panne à la fois**. Après chaque panne **et** après chaque correction, exécute sur R1 et R2 :

```text
clear crypto isakmp
clear crypto sa
```

## Méthode

1. `show crypto isakmp sa` : la phase 1 est-elle établie (`QM_IDLE`) ? Si non, le problème est dans l'authentification ou la politique IKE.
2. Si la phase 1 est bonne : `show crypto ipsec sa` : les compteurs `encaps` et `decaps` bougent-ils ? Sinon : ACL, transform-set.
3. `show crypto map` : le crypto map est-il appliqué à la bonne interface ?
4. `debug crypto isakmp` et `debug crypto ipsec` pendant un ping donnent la raison exacte. Arrête avec `undebug all`.

---

## Panne 1

Sur R2 :

```text
configure terminal
no crypto isakmp key Lab-Psk-2026 address 198.51.100.1
crypto isakmp key Autre-Cle-2026 address 198.51.100.1
end
```

**Symptôme.** Le ping de bout en bout échoue en permanence. `show crypto isakmp sa` n'affiche jamais `QM_IDLE`.
**À trouver :** l'état de la phase 1 et le message du debug IKE.

## Panne 2

Sur R2 :

```text
configure terminal
ip access-list extended VPN-B-VERS-A
 no permit ip 203.0.113.0 0.0.0.255 192.0.2.0 0.0.0.255
 permit ip 203.0.113.0 0.0.0.255 192.0.2.0 0.0.0.127
end
```

**Symptôme.** La phase 1 est établie (`QM_IDLE`), mais le ping échoue et aucun paquet n'est chiffré.
**À trouver :** pourquoi les ACL des deux sites ne sont plus en miroir, et le message du debug `crypto ipsec`.

## Panne 3

Sur R2 :

```text
configure terminal
no crypto ipsec transform-set TS-LAB esp-aes 256 esp-sha256-hmac
crypto ipsec transform-set TS-LAB esp-3des esp-sha-hmac
end
```

(Si IOS refuse la suppression du transform-set utilisé, retire d'abord le `crypto map` de l'interface, puis remets-le.)

**Symptôme.** Même effet que la panne 2 : phase 1 correcte, phase 2 en échec.
**À trouver :** le désaccord d'algorithmes, avec `show crypto ipsec transform-set` sur R1 et sur R2.

## Panne 4

Sur R1 :

```text
configure terminal
interface FastEthernet0/0
 no crypto map
end
```

**Symptôme.** Aucune négociation : `show crypto isakmp sa` est vide, le ping échoue.
**À trouver :** la commande qui indique sur quelles interfaces le crypto map est appliqué.

---

## Solutions

### Panne 1

**Cause.** Les deux routeurs n'ont pas la même clé partagée : l'authentification de la phase 1 échoue.
**Preuve.** `show crypto isakmp sa` : l'état reste `MM_NO_STATE` ou la ligne n'apparaît pas. `debug crypto isakmp` : message de type `IKE message ... failed its sanity check or is malformed`, signe d'une clé différente.
**Correction.**

```text
configure terminal
no crypto isakmp key Autre-Cle-2026 address 198.51.100.1
crypto isakmp key Lab-Psk-2026 address 198.51.100.1
end
clear crypto isakmp
clear crypto sa
```

### Panne 2

**Cause.** R2 désigne comme trafic intéressant une partie seulement de `192.0.2.0/24` (`/25`), alors que R1 désigne tout le réseau. Les deux côtés ne proposent pas les mêmes « identités » de trafic : la phase 2 est refusée (`proxy identities not supported`).
**Preuve.** `debug crypto ipsec` : `proxy identities not supported`. `show access-lists` sur R1 et R2 : les plages ne sont pas inversées l'une de l'autre.
**Correction.**

```text
configure terminal
ip access-list extended VPN-B-VERS-A
 no permit ip 203.0.113.0 0.0.0.255 192.0.2.0 0.0.0.127
 permit ip 203.0.113.0 0.0.0.255 192.0.2.0 0.0.0.255
end
clear crypto isakmp
clear crypto sa
```

### Panne 3

**Cause.** R2 propose `esp-3des esp-sha-hmac`, R1 `esp-aes 256 esp-sha256-hmac`. Aucun algorithme en commun : la phase 2 n'aboutit pas.
**Preuve.** `show crypto ipsec transform-set` : les deux listes diffèrent. `debug crypto ipsec` signale que la proposition n'est pas acceptable.
**Correction.** Remets sur R2 le même transform-set que sur R1 :

```text
configure terminal
no crypto ipsec transform-set TS-LAB esp-3des esp-sha-hmac
crypto ipsec transform-set TS-LAB esp-aes 256 esp-sha256-hmac
 mode tunnel
end
clear crypto isakmp
clear crypto sa
```

### Panne 4

**Cause.** Le crypto map n'est plus appliqué à l'interface de sortie de R1 : aucun trafic n'est examiné, donc aucun tunnel ne se négocie. Le ping part en clair, et R3 n'a pas de route vers `203.0.113.0/24`.
**Preuve.** `show crypto map` : `Interfaces using crypto map CMAP-LAB:` est vide.
**Correction.**

```text
configure terminal
interface FastEthernet0/0
 crypto map CMAP-LAB
end
```

## À retenir

Dans cet ordre : le crypto map est-il sur l'interface ? la phase 1 monte-t-elle (clé, politique) ? la phase 2 monte-t-elle (ACL en miroir, transform-set) ? les compteurs `encaps` et `decaps` bougent-ils ?
