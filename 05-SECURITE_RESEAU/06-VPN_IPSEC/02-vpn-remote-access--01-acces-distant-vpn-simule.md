**Niveau de difficulté : Avancé**

# Accès distant VPN : segmenter un client distant de test


## Scénario

Deux routeurs IOSv (`R1` et `R2`) relient des sous-réseaux de documentation dans un projet GNS3 isolé ; la mission porte sur « accès distant vpn : segmenter un client distant de test puis d'observer l'état du tunnel ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

> **Cadre de sécurité :** exercice exclusivement défensif, sur Packet Tracer/GNS3 ou des machines virtuelles isolées dont vous êtes responsable. N’effectuez aucune action sur un système tiers ou de production. Les secrets et adresses sont fictifs.

## Objectifs

Concevoir un accès distant limité à un sous-réseau de ressources de laboratoire et vérifier que la politique n’expose pas le réseau entier.

## Prérequis

Notions VPN, routage, ACL et authentification. Trois VMs Linux jetables (client, passerelle WireGuard à deux interfaces et serveur protégé) dans un réseau host-only GNS3; ce prototype pédagogique n’est pas une configuration Cisco IOS de production.

## Topologie isolée

Passerelle VPN avec `192.0.2.1/24` côté host-only et `198.51.100.1/24` côté réseau protégé; client distant simulé `192.0.2.10`; serveur protégé `198.51.100.20` avec passerelle `.1`. Sur la passerelle, les interfaces sont `eth0` (host-only) et `eth1` (LAN protégé). Aucun pont vers le réseau physique. Remplacer les clés par des clés de test locales, ne pas les publier.

## Manipulations

Exécuter les commandes sur les équipements de la maquette seulement. Adapter les noms d’interfaces aux images choisies; sauvegarder la configuration de départ et garder un accès console/local de secours. Les mots de passe/clefs ci-dessous sont des exemples jetables.

```text
# Sur chaque VM concernée, créer une paire WireGuard locale (ne jamais copier de clé privée dans le livrable)
sudo sh -c 'umask 077; wg genkey > /etc/wireguard/lab-private.key; wg pubkey < /etc/wireguard/lab-private.key > /etc/wireguard/lab-public.key'
sudo chmod 600 /etc/wireguard/lab-private.key
# Passerelle /etc/wireguard/wg0.conf:
[Interface]
Address = 10.10.10.1/24
ListenPort = 51820
PrivateKey = <CLE_PRIVEE_LOCALE_GATEWAY>
[Peer]
PublicKey = <CLE_PUBLIQUE_CLIENT>
AllowedIPs = 10.10.10.2/32
# Client /etc/wireguard/wg0.conf:
[Interface]
Address = 10.10.10.2/24
PrivateKey = <CLE_PRIVEE_LOCALE_CLIENT>
[Peer]
PublicKey = <CLE_PUBLIQUE_GATEWAY>
Endpoint = 192.0.2.1:51820
AllowedIPs = 10.10.10.0/24, 198.51.100.0/24
PersistentKeepalive = 25
# Protéger les fichiers wg0.conf (sudo chmod 600 /etc/wireguard/wg0.conf) et recopier seulement
# les clés publiques vers le pair correspondant. Sur la passerelle, règles temporaires et ciblées:
sudo sysctl -w net.ipv4.ip_forward=1
sudo iptables -A INPUT -i eth0 -s 192.0.2.10 -p udp --dport 51820 -j ACCEPT
sudo iptables -A FORWARD -i wg0 -o eth1 -s 10.10.10.2 -d 198.51.100.20 -p tcp --dport 22 -j ACCEPT
sudo iptables -A FORWARD -i eth1 -o wg0 -d 10.10.10.2 -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
sudo iptables -A FORWARD -i wg0 -d 198.51.100.0/24 -j DROP
```

## Validation

```text
sudo wg-quick up wg0
sudo wg show
ip route
# Exécuter `sudo wg-quick up wg0` sur le client et sur la passerelle; le serveur .20 utilise .1 comme passerelle.
# Tester uniquement SSH vers 198.51.100.20; vérifier que les autres services/hôtes sont bloqués.
```

### Résultats attendus

Le pair de test établit un handshake, et seul le réseau applicatif déclaré est routé via le VPN. La règle pare-feu limite le service à TCP/22 vers `.20`; l’accès aux autres sous-réseaux n’est pas permis. WireGuard sert ici à illustrer le modèle d’accès distant et les contrôles d’accès, pas à prétendre que l’IOS CCNA utilise WireGuard.

## Livrable

Livrer schéma, routes/AllowedIPs, règle autorisée/refusée, capture `wg show` expurgée des clés et réflexion sur MFA, journalisation et cycle de vie des certificats en production. Arrêter wg0 et détruire les clés de test.

## Dépannage et remise à zéro

Vérifiez d'abord le routage et les pings du réseau de transit, puis `show crypto ikev2 sa`, `show crypto isakmp sa` et `show crypto ipsec sa` selon le protocole employé. Une SA absente peut signaler une image sans fonction crypto, une proposition incompatible, une identité/PSK différente ou l'absence de trafic intéressant. Confirmez les commandes avec `crypto ?`; ne retirez pas le chiffrement pour faire passer le test. Restaurer le snapshot remet les deux pairs à l'état initial.
