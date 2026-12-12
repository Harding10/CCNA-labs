# Lab 06 — Raccorder un client Wi-Fi et vérifier le service

## Parcours

- **Difficulté principale :** Débutant +
- **Durée principale :** 75 min
- **Extension pratique :** Intermédiaire — 25 min
- **Prérequis :** Labs 01, 03 et 04 ; SSID, adresse IP et passerelle.

## Mission

Faites rejoindre un client à un SSID de laboratoire, vérifiez l'adressage et le chemin jusqu'à un service filaire. Modifiez une variable à la fois pour localiser une panne. Les observations radio, virtualisation et modèle de service doivent provenir d'un outil ou d'une maquette, pas d'une comparaison de définitions.

## Maquette Packet Tracer

Utilisez un routeur sans-fil/AP, un PC filaire, un client Wi-Fi et un serveur. Configurez le routeur/AP :

- SSID : `CCNA-LAB` (réseau privé contrôlé uniquement).
- Sécurité : WPA2-PSK/AES si disponible, mot de passe temporaire propre au lab; aucun réseau ouvert.
- LAN : `192.168.50.1/24`; pool DHCP `192.168.50.100` à `.149`; DNS `192.168.50.10`.
- Serveur branché au LAN : `192.168.50.10/24`, passerelle `192.168.50.1`, services HTTP et DNS activés; dans **Services > DNS**, créez `web.lab` → `192.168.50.10`.
- PC filaire : `192.168.50.20/24`, passerelle `.1`; client Wi-Fi en DHCP.

Dans le panneau **Wireless** de l'AP, créez le SSID et la clé. Associez le client au SSID via son interface **Desktop > PC Wireless** ou remplacez le module si nécessaire. Sur le PC Wi-Fi, vérifiez l'association et faites `ipconfig`. Testez dans cet ordre : ping passerelle, ping `192.168.50.10`, puis navigateur vers `http://web.lab`. Le DNS du client doit pointer vers `192.168.50.10`.

## Manipulations de dépannage

1. Relevez SSID associé, adresse, masque, passerelle, DNS et résultat de chaque test.
2. Changez temporairement la clé sur le client seulement. Vérifiez que l'association échoue. Rétablissez la clé identique à l'AP.
3. Si l'outil le permet, configurez le client en statique avec une adresse correcte puis remettez-le en DHCP. Observez la différence entre association radio et attribution IP.
4. Désactivez/réactivez le lien Ethernet AP–switch dans la maquette. Vérifiez l'association côté client, le ping de passerelle et le retour du service après rétablissement.
5. Si les paramètres radio sont exposés, comparez deux emplacements/canaux dans le simulateur et relevez uniquement les valeurs observées. Packet Tracer ne mesure pas un environnement RF réel; n'inventez pas de portée ou débit.

### Alternative locale sans Cisco : client Linux et service local

Sur votre propre poste Linux doté du Wi-Fi, utilisez une connexion personnelle/autorisé et ne changez pas ses paramètres :

```bash
nmcli device status
nmcli device wifi list
nmcli connection show --active
ip -br addr
ip route
iw dev
```

Identifiez votre SSID actif, interface, adresse et route par défaut. Prouvez ensuite la connectivité au routeur de votre réseau avec `ping -c 3 <passerelle>` (adresse indiquée par `ip route`), puis consultez la qualité de lien par `iw dev <interface-wifi> link`. Pour pratiquer le service sans toucher au réseau, ouvrez un terminal et lancez `python3 -m http.server 8000 --bind 127.0.0.1`; dans un autre, exécutez `curl http://127.0.0.1:8000/`. Arrêtez le serveur par Ctrl+C. Cela teste le service local, pas l'accès Wi-Fi au serveur.

## Relevé pratique virtualisation / cloud

1. Sur Linux, exécutez `systemd-detect-virt` et `lscpu | grep -E 'Hypervisor|Virtualization'`; sur Windows, ouvrez **Gestionnaire des tâches > Performances > CPU** et relevez la présence d'un hyperviseur. Consignez ce que le système rapporte. Si un hyperviseur de type 2 est déjà installé, démarrez une VM existante et relevez son interface/adresse réseau sans créer de VM ni changer les réglages de l'hôte.
2. Dans une plateforme cloud d'apprentissage déjà fournie par votre cours, ouvrez une ressource de calcul ou une application d'exemple et relevez le panneau qui montre qui gère l'OS et qui gère l'application. À défaut d'accès cloud, utilisez la page de détails d'une VM locale et indiquez « cloud non disponible »; ne créez pas de ressource facturable.
3. Remplissez un court relevé de mesures (outil, valeur/état, conclusion limitée à ce que l'outil a montré). Ce relevé remplace toute question d'exposé.

## Dépannage attendu

| Symptôme | Vérification suivante |
|---|---|
| Client ne rejoint pas le SSID | SSID, clé, bande prise en charge et état de l'interface |
| Associé mais sans adresse valide | DHCP, pool, VLAN/bridge et lien AP–switch |
| Adresse correcte mais passerelle injoignable | Préfixe, VLAN, passerelle et filtrage |
| Passerelle accessible, HTTP indisponible | Ping/route vers serveur, service HTTP et pare-feu |

Un AP peut ponter vers un LAN mais ne pas assurer routage, DHCP ou accès Internet. Les routeurs sans-fil intégrés peuvent réunir ces fonctions; observez la configuration du modèle utilisé.

## Extension pratique — second client et attribution DHCP

Ajoutez un deuxième client au SSID `CCNA-LAB`. Laissez-le en DHCP, relevez son adresse du pool `.100`–`.149`, puis testez le ping vers `192.168.50.1` et la page `http://web.lab`. Dans une deuxième passe, fixez temporairement son adresse à `192.168.50.101/24`, passerelle `.1`, DNS `.10`; refaites les tests, puis remettez DHCP. Résultat attendu : les deux modes joignent la passerelle et le serveur si les paramètres sont corrects. Ne réutilisez jamais `.101` si elle est déjà attribuée à un autre client.

## À rendre

Paramètres non secrets, pings/HTTP, panne introduite et rétablie, sortie Wi-Fi ou relevé de simulation. Ne rendez jamais la clé Wi-Fi ni une donnée de connexion personnelle.
