# Lab 07 — Diagnostiquer un service avec les outils IP et une capture

## Parcours

- **Difficulté principale :** Intermédiaire
- **Durée principale :** 65 min
- **Extension pratique :** Intermédiaire — 25 min
- **Prérequis :** Labs 02 et 04 ; commandes de base et adresse IP.

## Mission

Diagnostiquez un service HTTP de laboratoire depuis le client en progressant de la configuration locale au service. Réalisez une requête TCP et une résolution DNS/échange UDP si un résolveur de lab est disponible. Distinguez observations et déductions.

## Topologie Packet Tracer

Client `192.0.2.10/24`, passerelle `192.0.2.1`, DNS `192.0.2.20`; serveur `192.0.2.20/24`, passerelle `.1`, HTTP actif; routeur R1 G0/0=`192.0.2.1/24`. Les adresses sont réservées à la documentation. Dans **Services > HTTP** du serveur, activez HTTP; dans **Services > DNS**, activez DNS et créez l'enregistrement `web.lab` → `192.0.2.20`. Le client et le service DNS doivent pointer vers `.20`.

## Procédure de diagnostic

Depuis l'invite du client, relevez les paramètres avec `ipconfig`. Puis testez dans l'ordre :

1. `ping 127.0.0.1` (pile locale);
2. `ping 192.0.2.10` (adresse locale, si l'outil le permet);
3. `ping 192.0.2.1` (passerelle);
4. `ping 192.0.2.20` (serveur);
5. `nslookup web.lab` si disponible;
6. ouvrez `http://web.lab` dans le navigateur.

Utilisez **Simulation** et filtrez DNS, TCP, HTTP et ICMP. Notez le premier test qui échoue. Désactivez temporairement le service HTTP sur le serveur sans changer son adresse : comparez ping et navigateur, puis réactivez HTTP. Si ping échoue, n'en déduisez pas seul que l'hôte est éteint : ICMP peut être filtré.

### Alternative locale sans Cisco : service TCP et capture Linux

Sur Linux/macOS avec Python 3, dans un terminal démarrez :

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Dans un deuxième terminal, capturez le handshake :

```bash
sudo tcpdump -ni lo -vv 'tcp port 8000'
```

Dans un troisième :

```bash
curl -v http://127.0.0.1:8000/
```

Repérez SYN, SYN-ACK et ACK puis la requête/réponse HTTP. Arrêtez capture et serveur avec Ctrl+C. Le service loopback est TCP, sans DNS ni trajet vers un autre hôte. Pour observer une requête DNS locale sans interroger un domaine tiers, utilisez `getent hosts localhost` (Linux) ou `nslookup localhost` (si disponible); relevez la réponse et vérifiez si elle provient d'un cache/fichier local plutôt que d'un échange UDP réseau. Dans Packet Tracer, utilisez `nslookup web.lab` pour l'échange DNS du lab.

## Outils à manipuler

| Besoin | Windows | Linux | macOS |
|---|---|---|---|
| Configuration | `ipconfig /all` | `ip addr`, `ip route` | `ifconfig`, `route -n get default` |
| Chemin | `route print`, `tracert <cible>` | `ip route`, `traceroute <cible>` | `traceroute <cible>` |
| DNS | `nslookup <nom>` | `getent hosts <nom>`, `dig <nom>` ou `nslookup` | `scutil --dns`, `dig <nom>` |
| Service | navigateur / `curl` si installé | `curl -v http://<hôte>/` | `curl -v http://<hôte>/` |

`traceroute` peut afficher `*` si un équipement ne répond pas aux messages TTL dépassé; cela n'établit pas à lui seul une panne. Une adresse IP atteignable ne prouve pas que le service écoute.

## Correction et observations attendues

- Loopback vérifie surtout la pile IP de l'hôte, pas le câble ou la passerelle.
- Si la passerelle est injoignable, contrôlez d'abord adresse, masque, lien, VLAN et filtrage local.
- Si la passerelle répond et le serveur ne répond pas, vérifiez routes, adressage serveur et filtrage.
- Si l'accès par IP fonctionne mais que `web.lab` échoue, contrôlez l'adresse DNS et l'enregistrement.
- Si le ping serveur fonctionne mais que HTTP échoue après arrêt du service, le réseau IP est opérationnel mais l'application ne répond pas.
- TCP affiche normalement SYN → SYN-ACK → ACK pour une nouvelle connexion; UDP n'a pas de handshake TCP. DNS utilise souvent UDP, mais le protocole peut aussi recourir à TCP.
- Un numéro de port est un indice, pas une preuve d'identité du service. Capturez seulement votre maquette ou votre hôte.

## Extension pratique — panne de passerelle

Dans Packet Tracer, changez temporairement la passerelle du client en `192.0.2.254`, puis répétez les pings vers le serveur. Restaurez `.1`, effacez/réinitialisez les événements et refaites le test. Indiquez à quel test le symptôme apparaît et pourquoi le DNS ne peut pas résoudre la panne de route.

## À rendre

Paramètres IP expurgés, commandes, captures ou sorties annotées, panne introduite/restaurée, et diagnostic qui sépare connectivité, DNS et service applicatif.
