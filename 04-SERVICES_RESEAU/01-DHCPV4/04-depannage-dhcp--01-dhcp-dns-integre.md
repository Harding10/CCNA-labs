**Niveau de difficulté : Junior**

# Lab 03 — Intégrer DHCP et DNS

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans un LAN GNS3 isolé `192.0.2.0/24`, R1 fournit le service DHCP à PC-A (VPCS) ; la mission porte sur « intégrer dhcp et dns ».

## Mission

- **Difficulté :** débutant · **Durée :** 45–60 min
- **Scénario :** installez trois postes dans le LAN d'une agence. R1 distribue les baux; le serveur local résout `intranet.lab.test` et sert une page HTTP de test.
- **Matériel :** Packet Tracer ou GNS3, routeur IOS, commutateur, 3 clients et serveur. Dans Packet Tracer, le serveur intégré suffit; dans GNS3, un serveur Linux fournit DNS/HTTP et DHCP si l'image IOS ne le fait pas.

## Topologie et adressage

`PC1, PC2, PC3 — S1 — R1 G0/0 — S1 — DNS/HTTP`

Le serveur et les postes sont dans le même VLAN/LAN.

| Nœud | Configuration |
|---|---|
| R1 G0/0 | `192.168.10.1/24` |
| DNS/HTTP | `192.168.10.10/24`, passerelle `192.168.10.1` |
| Pool clients | `192.168.10.100–192.168.10.149` |
| Enregistrement | `intranet.lab.test` → `192.168.10.10` |

## Manipulations

1. Montez les liens; configurez l'IP statique du serveur. Vérifiez le ping vers `192.168.10.1`.
2. Configurez R1 et activez DHCP sur les trois postes.
3. Configurez la résolution DNS et le serveur HTTP suivant la variante choisie.
4. Renouvelez les baux, puis testez DHCP, DNS et HTTP avec les commandes ci-dessous.
5. Pour l'exercice facultatif du second LAN, déplacez un poste dans `192.168.11.0/24`, configurez la passerelle `192.168.11.1`, puis suivez une seule variante : pool DHCP local sur R1 ou relais vers le serveur DHCP.

## Configuration complète — Cisco IOS

Adaptez uniquement le nom de l'interface si nécessaire.

```text
enable
configure terminal
interface GigabitEthernet0/0
 description LAB-DHCP-DNS
 ip address 192.168.10.1 255.255.255.0
 no shutdown
exit
ip dhcp excluded-address 192.168.10.1 192.168.10.99
ip dhcp excluded-address 192.168.10.150 192.168.10.254
ip dhcp pool LAB-LAN
 network 192.168.10.0 255.255.255.0
 default-router 192.168.10.1
 dns-server 192.168.10.10
 domain-name lab.test
 lease 0 2
end
```

Vérifiez que l'interface est `up/up` avant de solliciter un client.

## DNS/HTTP sur Packet Tracer

Sur un serveur connecté au LAN :

1. **Desktop > IP Configuration** : adresse statique `192.168.10.10`, masque `255.255.255.0`, passerelle `192.168.10.1`.
2. **Services > DNS** : activer `DNS`, ajouter un enregistrement `A` de nom `intranet.lab.test` et d'adresse `192.168.10.10`.
3. **Services > HTTP** : activer `HTTP`.
4. Sur PC1, Desktop > IP Configuration > DHCP. Répéter sur PC2/PC3.

Si l'image IOS Packet Tracer ne prend pas en charge les pools DHCP, activer le service DHCP du serveur et créer un pool `LAN` : passerelle `192.168.10.1`, DNS `192.168.10.10`, départ `192.168.10.100`, masque `/24`, maximum 50 clients. Ne faites fonctionner qu'un seul serveur DHCP pour ce LAN.

Si l'image IOS utilisée dans GNS3 ne sert pas DHCP, fournir le bail depuis le serveur Linux avec `dnsmasq` : ajouter ces lignes à `/etc/dnsmasq.d/lab-test.conf`, puis redémarrer `dnsmasq`. Dans cette variante, retirer le pool DHCP IOS (ou éteindre son service) avant de renouveler les baux.

```ini
dhcp-range=192.168.10.100,192.168.10.149,255.255.255.0,2h
dhcp-option=option:router,192.168.10.1
dhcp-option=option:dns-server,192.168.10.10
dhcp-option=option:domain-name,lab.test
```

Le routeur doit garder `192.168.10.1/24` sur le LAN; il n'est pas nécessaire qu'il fournisse lui-même le service DHCP.

## DNS/HTTP avec un serveur Linux

Le serveur doit déjà porter `192.168.10.10/24` avec la route par défaut via `.1`. Sur cette VM isolée, installer seulement les paquets absents :

```sh
sudo apt-get update
sudo apt-get install -y dnsmasq curl
```

Créer `/etc/dnsmasq.d/lab-test.conf` (remplacer `eth0` par l'interface du LAN) :

```ini
interface=eth0
bind-interfaces
listen-address=127.0.0.1,192.168.10.10
no-resolv
local=/lab.test/
host-record=intranet.lab.test,192.168.10.10
```

Valider et démarrer DNS, puis servir une page HTTP sur la même adresse :

```sh
sudo dnsmasq --test
sudo systemctl restart dnsmasq
mkdir -p "$HOME/lab-web"
printf 'DHCP-DNS lab OK\n' > "$HOME/lab-web/index.html"
cd "$HOME/lab-web"
python3 -m http.server 8080 --bind 192.168.10.10
```

Laisser le serveur HTTP au premier plan pendant les tests. `dnsmasq` ici ne fournit que le nom de test, pas un résolveur général. Pour Linux, tester `http://intranet.lab.test:8080/`; le serveur HTTP Packet Tracer utilise le port standard 80.

## Relais DHCP facultatif — IOS

Pour l'exercice de relais, placer le serveur DHCP sur le réseau `192.168.10.0/24` et un client sur le réseau `192.168.11.0/24`. Configurer R1 comme suit. Ici le pool `LAB-RELAY` est fourni par R1; **ne configurez pas** `ip helper-address` dans ce cas, car le routeur sert déjà DHCP localement. Pour tester réellement le relais, héberger à la place le pool `192.168.11.0/24` sur le serveur DHCP à `192.168.10.10`, et ajouter le helper sur l'interface client :

```text
configure terminal
interface GigabitEthernet0/1
 description PASSERELLE-CLIENTS-RELAIS
 ip address 192.168.11.1 255.255.255.0
 no shutdown
exit
ip dhcp excluded-address 192.168.11.1 192.168.11.99
ip dhcp pool LAB-RELAY
 network 192.168.11.0 255.255.255.0
 default-router 192.168.11.1
 dns-server 192.168.10.10
end
```

Pour l'option relais du serveur Linux, désactiver le pool `LAB-RELAY` IOS et configurer le serveur DNS/DHCP en statique avec une route de retour vers `192.168.11.0/24` via `192.168.10.1`. Remplacer les lignes `dhcp-range` de l'exemple dnsmasq par :

```ini
dhcp-range=192.168.11.100,192.168.11.149,255.255.255.0,2h
dhcp-option=option:router,192.168.11.1
dhcp-option=option:dns-server,192.168.10.10
dhcp-option=option:domain-name,lab.test
```

Puis sur R1, configurer `ip helper-address 192.168.10.10` sous l'interface G0/1. Le routage aller/retour entre le réseau client et le serveur doit fonctionner. Ne laissez pas deux serveurs DHCP actifs pour le même sous-réseau.

## Tests, correction et critères de réussite

Sur les clients, relancer l'acquisition :

```text
Linux :   sudo dhclient -r <interface> && sudo dhclient <interface>
Windows : ipconfig /release puis ipconfig /renew
```

Puis vérifier l'adresse, la route et les services :

```text
Linux :   ip address; ip route; nslookup intranet.lab.test 192.168.10.10
          curl http://intranet.lab.test:8080/
Windows : ipconfig /all; nslookup intranet.lab.test 192.168.10.10
          (navigateur) http://intranet.lab.test/
```

Sur R1 :

```text
show ip interface brief
show ip dhcp pool
show ip dhcp binding
show ip dhcp conflict
```

**Réussite si :** chaque poste reçoit une adresse `.100–.149`, masque `/24`, passerelle `.1` et DNS `.10`; aucun bail n'utilise l'adresse du serveur; la requête A renvoie `.10`; la page HTTP affiche `DHCP-DNS lab OK`; les baux apparaissent dans `show ip dhcp binding`. Si une étape échoue, vérifier le VLAN/lien, l'état de G0/0, le DHCP unique, l'adresse du serveur et la résolution DNS avant de retester.

## Dépannage et remise à zéro

Vérifiez `show ip interface brief`, `show ip dhcp pool` et `show ip dhcp binding`; sur VPCS, contrôlez `show ip` et renouvelez avec `ip dhcp`. Confirmez que l'interface LAN est active et que les exclusions ne couvrent pas toute la plage. Restaurez le snapshot ou redémarrez le routeur sans sauvegarder pour remettre le lab à zéro.
