# Lab 01 — VPN IPsec entre deux sites

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-VPN-IPSEC-7C3AED?style=for-the-badge" alt="Domaine vpn-ipsec">
</div>

**Niveau : Intermédiaire**

## Objectif

Relier le LAN `192.0.2.0/24` du site A et le LAN `203.0.113.0/24` du site B par un tunnel IPsec qui traverse un « Internet » incapable de les router, et prouver que le trafic est chiffré.

## Scénario professionnel

Vous êtes administrateur réseau dans une entreprise multi-sites qui doit interconnecter le LAN du site A (`192.0.2.0/24`, sur R1) et celui du site B (`203.0.113.0/24`, sur R2) à travers le réseau opérateur R3 (`198.51.100.0/30`).

L'opérateur R3 ne possède aucune route vers vos réseaux privés et le trafic sensible ne doit jamais circuler en clair sur cette liaison publique.

Votre mission consiste à :

1. Configurer l'adressage IP et le routage par défaut sur R1, R2 et R3 et vérifier l'absence de routage LAN sur R3.
2. Déployer la phase 1 (ISAKMP/IKE) et la phase 2 (transform-set, ACL en miroir et crypto map) en miroir sur R1 et R2.
3. Générer du trafic intéressant entre `Loopback1` de R1 et `203.0.113.1`, puis vérifier les SA IKE (`QM_IDLE`) et IPsec.
4. Capturer le trafic entre R1 et R3 dans Wireshark pour prouver l'encapsulation ESP chiffrée.

## Topologie

La maquette commune du [README](README.md).

```text
R1 (Lo1 192.0.2.1) ──── R3 (ISP) ──── R2 (Lo1 203.0.113.1)
```

## Prérequis

[Routage statique, lab 03](../13-Routage-statique/lab-03-intermediaire-route-par-defaut.md) (route par défaut) et [ACL, lab 02](../17-ACL/lab-02-intermediaire-acl-etendue.md) (une ACL désigne ici le trafic à protéger).

## Configuration

### R3 (fournisseur d'accès)

```text
enable
configure terminal
hostname R3
interface FastEthernet0/0
 ip address 198.51.100.2 255.255.255.252
 no shutdown
exit
interface GigabitEthernet1/0
 ip address 198.51.100.5 255.255.255.252
 no shutdown
end
write memory
```

### R1

```text
enable
configure terminal
hostname R1
interface Loopback1
 description LAN-SITE-A
 ip address 192.0.2.1 255.255.255.0
exit
interface FastEthernet0/0
 description VERS-INTERNET
 ip address 198.51.100.1 255.255.255.252
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 198.51.100.2
crypto isakmp policy 10
 encryption aes 256
 hash sha256
 authentication pre-share
 group 14
 lifetime 86400
exit
crypto isakmp key Lab-Psk-2026 address 198.51.100.6
crypto ipsec transform-set TS-LAB esp-aes 256 esp-sha256-hmac
 mode tunnel
exit
ip access-list extended VPN-A-VERS-B
 permit ip 192.0.2.0 0.0.0.255 203.0.113.0 0.0.0.255
exit
crypto map CMAP-LAB 10 ipsec-isakmp
 set peer 198.51.100.6
 set transform-set TS-LAB
 match address VPN-A-VERS-B
exit
interface FastEthernet0/0
 crypto map CMAP-LAB
end
write memory
```

### R2

```text
enable
configure terminal
hostname R2
interface Loopback1
 description LAN-SITE-B
 ip address 203.0.113.1 255.255.255.0
exit
interface FastEthernet0/0
 description VERS-INTERNET
 ip address 198.51.100.6 255.255.255.252
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 198.51.100.5
crypto isakmp policy 10
 encryption aes 256
 hash sha256
 authentication pre-share
 group 14
 lifetime 86400
exit
crypto isakmp key Lab-Psk-2026 address 198.51.100.1
crypto ipsec transform-set TS-LAB esp-aes 256 esp-sha256-hmac
 mode tunnel
exit
ip access-list extended VPN-B-VERS-A
 permit ip 203.0.113.0 0.0.0.255 192.0.2.0 0.0.0.255
exit
crypto map CMAP-LAB 10 ipsec-isakmp
 set peer 198.51.100.1
 set transform-set TS-LAB
 match address VPN-B-VERS-A
exit
interface FastEthernet0/0
 crypto map CMAP-LAB
end
write memory
```

Si ton image refuse `hash sha256`, `group 14` ou `esp-sha256-hmac`, utilise `hash sha`, `group 2` et `esp-sha-hmac` **des deux côtés** : les paramètres doivent être identiques.

## Les deux phases

| Phase | Rôle | Configuré par |
|---|---|---|
| 1 (IKE / ISAKMP) | Les deux routeurs s'authentifient (clé partagée) et créent un canal sécurisé | `crypto isakmp policy`, `crypto isakmp key` |
| 2 (IPsec) | Négociation du chiffrement du trafic réel | `transform-set`, `crypto map`, ACL |

L'ACL désigne le **trafic intéressant** : seul ce qu'elle autorise est chiffré. Chaque site a l'ACL **en miroir** de l'autre.

## Vérification

1. Avant : sur R3, `show ip route` : aucune route vers `192.0.2.0/24` ni `203.0.113.0/24`. Sur R1, `ping 203.0.113.1` (sans VPN) échouerait par défaut.
2. Sur R1 : `ping 203.0.113.1 source Loopback1 repeat 10`. Les premiers paquets peuvent se perdre (le temps que le tunnel s'établisse), puis les réponses arrivent.
3. Sur R1 : `show crypto isakmp sa`. Une ligne vers `198.51.100.6`, état **`QM_IDLE`**, statut `ACTIVE` : la phase 1 est établie.
4. Sur R1 : `show crypto ipsec sa`. Les compteurs `#pkts encaps` et `#pkts decaps` sont supérieurs à zéro, ainsi que `#pkts encrypt` et `#pkts decrypt`. Les deux sens fonctionnent.
5. Sur R2 : `show crypto isakmp sa` et `show crypto ipsec sa` : mêmes constats, en miroir.
6. **Preuve du chiffrement.** Dans GNS3, clic droit sur le lien `R1` – `R3`, **Start capture**. Relance le ping. Dans Wireshark, le trafic est du **ESP** (protocole IP 50) : on ne voit ni ICMP ni les adresses `192.0.2.1` / `203.0.113.1`, seulement `198.51.100.1` vers `198.51.100.6`. Sans VPN, tu y verrais l'ICMP en clair.

## À retenir

- Un VPN site à site chiffre seulement le trafic désigné par l'ACL, entre les deux sites.
- Les deux extrémités doivent s'accorder sur **tout** : clé, algorithmes, groupe, ACL en miroir. Une seule différence et rien ne monte.
- Le fournisseur d'accès (R3) ne voit que du trafic entre `198.51.100.1` et `198.51.100.6`, sans rien savoir des LAN.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| `show crypto isakmp sa` est vide | Clé identique des deux côtés ? Les politiques de phase 1 sont-elles identiques ? `crypto map` est-il sur `f0/0` ? |
| Phase 1 `QM_IDLE` mais compteurs à zéro | Les ACL sont-elles en miroir ? Le ping utilise-t-il `source Loopback1` ? |
| Les premiers pings échouent | Normal : le tunnel se monte au premier paquet. |

**Suite : [lab 02](lab-02-avance-depannage-ipsec.md).**
