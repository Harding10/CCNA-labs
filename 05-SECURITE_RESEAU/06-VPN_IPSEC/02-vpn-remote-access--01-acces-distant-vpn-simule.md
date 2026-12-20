**Niveau de difficulté : Avancé**

# Accès distant VPN — client Linux vers une passerelle Cisco FlexVPN

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>

## Scénario

Dans une maquette GNS3 isolée, un IOS XE R1 fournit le service VPN d'accès distant. Une VM Linux cliente utilise strongSwan comme client IKEv2; une seconde VM Linux représente uniquement la ressource protégée derrière R1. Le client ne doit joindre qu'un hôte de test précis.

> **Périmètre sûr :** aucun nœud Cloud/NAT ni lien vers un réseau de production. Les PSK sont temporaires et propres au TP. N'effectuez pas ces essais sur une passerelle ou un client tiers.

## Objectifs

- Distinguer le rôle de la passerelle Cisco, du client IKEv2 et du réseau protégé.
- Configurer un pool d'adresses FlexVPN et une politique d'autorisation sur IOS XE.
- Contrôler le tunnel et limiter le trafic déchiffré à une adresse de test.

## Matériel et prérequis

- GNS3 avec un routeur IOS XE/CSR1000v dont la version prend explicitement en charge FlexVPN remote access, IKEv2, Virtual-Template et IPsec. Vérifiez les commandes avec `crypto ikev2 ?` et `interface Virtual-Template ?`; IOSv/Packet Tracer ne garantissent pas le support requis.
- Deux VM Linux jetables dans la maquette : client strongSwan sur le réseau de transit et serveur de test sur le LAN protégé. Elles sont uniquement le client et le serveur de la maquette Cisco; le routeur VPN reste R1.
- Console locale R1. Les commandes de client supposent strongSwan avec `ipsec.conf` et `ipsec.secrets`; les noms de services peuvent varier selon la distribution.

Si l'image Cisco ne fournit pas FlexVPN remote access, consignez la fonction manquante et arrêtez la configuration. Ne remplacez pas R1 par une passerelle WireGuard/Linux.

## Topologie et adressage

```text
Client strongSwan .10/24 ── SW1 ── R1 G0/0 192.0.2.1/24
                                      R1 G0/1 198.51.100.1/24 ── SW2 ── Serveur .20/24
                                                                              .21/24 (test refus)
       Pool VPN attribué au client : 10.10.10.10–10.10.10.20
```

| Équipement | Adresse | Rôle |
|---|---|---|
| Client Linux | `192.0.2.10/24` | Client IKEv2; PSK et identité temporaires |
| R1 G0/0 | `192.0.2.1/24` | Terminaison VPN côté transit |
| R1 G0/1 | `198.51.100.1/24` | Passerelle du réseau protégé |
| Serveur Linux | `198.51.100.20/24` | Cible autorisée du test ICMP |
| Alias du serveur | `198.51.100.21/24` | Cible de contrôle à refuser |
| Pool FlexVPN | `10.10.10.10–10.10.10.20` | Adresse virtuelle attribuée au client |

Raccordez les trois nœuds aux commutateurs GNS3 indiqués. Le transit et le LAN utilisent des adresses de documentation; aucune route vers un réseau extérieur n'est configurée. Le serveur protégé utilise R1 comme passerelle pour le retour vers le pool VPN.

## Étapes

1. **Préparer et vérifier le réseau Cisco.** Sur R1, configurez les deux interfaces :

   ```text
   configure terminal
   interface GigabitEthernet0/0
    description TRANSIT_LAB
    ip address 192.0.2.1 255.255.255.0
    no shutdown
   exit
   interface GigabitEthernet0/1
    description LAN_PROTEGE_LAB
    ip address 198.51.100.1 255.255.255.0
    no shutdown
   end
   show ip interface brief
   ```

   Sur le client Linux, adaptez `eth0` puis attribuez l'adresse :

   ```sh
   sudo ip addr replace 192.0.2.10/24 dev eth0
   sudo ip link set eth0 up
   ```

   Sur le serveur Linux :

   ```sh
   sudo ip addr replace 198.51.100.20/24 dev eth0
   sudo ip addr replace 198.51.100.21/24 dev eth0
   sudo ip link set eth0 up
   sudo ip route replace default via 198.51.100.1
   ```

   Vérifiez d'abord le ping client→`192.0.2.1` et R1→`198.51.100.20`.

2. **Vérifier la capacité avant configuration.** Sur R1, contrôlez `show version` et l'aide `crypto ikev2 ?`. Vérifiez également que l'image propose `crypto ikev2 authorization policy`, `crypto ikev2 keyring`, `virtual-template` et `tunnel protection ipsec profile`. Si une fonction manque, ne poursuivez pas avec une configuration partielle.

3. **Créer le pool, l'autorisation et le profil FlexVPN sur R1.** Remplacez les deux occurrences de `<PSK_TEMPORAIRE>` par la même PSK aléatoire réservée à cette maquette; ne la copiez pas dans le livrable.

   ```text
   configure terminal
   aaa new-model
   aaa authorization network FLEXVPN-LOCAL local
   aaa authorization user psk cached
   ip local pool FLEXVPN-POOL 10.10.10.10 10.10.10.20
   !
   crypto ikev2 authorization policy FLEXVPN-AUTHZ
    pool FLEXVPN-POOL
    route set interface
   !
   crypto ikev2 keyring FLEXVPN-KEYRING
    peer FLEXVPN-CLIENT
     address 0.0.0.0 0.0.0.0
     pre-shared-key local <PSK_TEMPORAIRE>
     pre-shared-key remote <PSK_TEMPORAIRE>
   !
   crypto ikev2 proposal FLEXVPN-PROP
    encryption aes-cbc-256
    integrity sha256
    group 14
   crypto ikev2 policy 10
    proposal FLEXVPN-PROP
   !
   crypto ikev2 profile FLEXVPN-PROFILE
    match identity remote key-id FLEXVPN-CLIENT
    identity local fqdn vpn.lab.test
    authentication remote pre-share
    authentication local pre-share
    keyring local FLEXVPN-KEYRING
    aaa authorization group psk list FLEXVPN-LOCAL FLEXVPN-AUTHZ
    virtual-template 1
   !
   crypto ipsec transform-set FLEXVPN-ESP esp-aes 256 esp-sha256-hmac
    mode tunnel
   crypto ipsec profile FLEXVPN-IPSEC
    set transform-set FLEXVPN-ESP
    set ikev2-profile FLEXVPN-PROFILE
   !
   interface Loopback0
    ip address 10.255.0.1 255.255.255.255
   !
   interface Virtual-Template1 type tunnel
    ip unnumbered Loopback0
    tunnel mode ipsec ipv4
    tunnel protection ipsec profile FLEXVPN-IPSEC
   end
   ```

4. **Appliquer la politique d'accès minimale.** Limitez les paquets déchiffrés à ICMP echo vers le serveur `.20`; le reste du trafic du pool VPN est refusé. Cette ACL s'applique à l'interface virtuelle d'accès distant, pas à l'interface physique de transit :

   ```text
   configure terminal
   ip access-list extended FLEXVPN-LIMIT
    permit icmp 10.10.10.0 0.0.0.255 host 198.51.100.20 echo
    deny ip 10.10.10.0 0.0.0.255 any log
   interface Virtual-Template1
    ip access-group FLEXVPN-LIMIT in
   end
   ```

5. **Configurer le client strongSwan.** Sur la VM cliente uniquement, ajoutez à `/etc/ipsec.conf` un profil de TP; remplacez l'adresse locale de l'interface si nécessaire :

   ```text
   config setup
       charondebug="ike 1, knl 1, cfg 1"
   conn FLEXVPN-LAB
       keyexchange=ikev2
       ike=aes256-sha256-modp2048!
       esp=aes256-sha256!
       left=192.0.2.10
       leftid=@FLEXVPN-CLIENT
       leftauth=psk
       leftsourceip=%config
       right=192.0.2.1
       rightid=@vpn.lab.test
       rightauth=psk
       rightsubnet=198.51.100.0/24
       auto=add
   ```

   Ajoutez localement à `/etc/ipsec.secrets` (droits `600`) la ligne `@FLEXVPN-CLIENT @vpn.lab.test : PSK "<PSK_TEMPORAIRE>"`. N'incluez jamais ce fichier dans le rendu ni dans le dépôt. Rechargez la configuration strongSwan selon la distribution, puis lancez `sudo ipsec up FLEXVPN-LAB`.

6. **Vérifier l'autorisation et le refus.** Depuis le client connecté, exécutez `ipsec statusall`, `ip route`, puis `ping -c 3 198.51.100.20` et `ping -c 3 198.51.100.21`. Sur R1, relevez `show crypto ikev2 sa`, `show crypto ipsec sa`, `show ip access-lists FLEXVPN-LIMIT` et `show ip interface brief | include Virtual-Access`.

## Résultats attendus

Le client reçoit une adresse dans le pool `10.10.10.10–10.10.10.20`, la SA IKEv2/IPsec apparaît sur R1 et les compteurs ACL augmentent. L'echo vers `198.51.100.20` est permis; l'echo vers `.21` est refusé par l'ACL, même si les deux adresses répondent sur le LAN local. Les noms de commandes d'état peuvent différer selon IOS XE.

## Livrable

Remettez le schéma, les sorties d'adressage, l'extrait de configuration Cisco sans PSK, les états IKEv2/IPsec expurgés et le tableau des deux essais autorisé/refusé. Expliquez le rôle du pool, de l'identité IKEv2 et de l'ACL.

## Dépannage et remise à zéro

- Si le client ne joint pas `192.0.2.1`, corrigez d'abord le lien/adressage; si R1 ne joint pas `.20`, vérifiez G0/1 et le serveur.
- Si aucune SA ne s'établit, comparez identité `FLEXVPN-CLIENT`, identité locale `vpn.lab.test`, PSK et propositions IKE/IPsec. Ne baissez pas les paramètres cryptographiques pour contourner l'erreur.
- Si aucun pool n'est attribué, vérifiez `aaa authorization`, la politique d'autorisation et les sorties `show crypto ikev2 sa detailed`.
- Arrêtez la connexion avec `sudo ipsec down FLEXVPN-LAB`, supprimez la PSK et les fichiers temporaires du client, puis restaurez un snapshot GNS3 ou retirez sur R1 les objets `FLEXVPN-*`, `Virtual-Template1` et `Loopback0` ajoutés par ce TP. Ne sauvegardez pas la configuration sur un équipement partagé.
