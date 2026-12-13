**Niveau de difficulté : Intermédiaire**

# Lab 06 — Raccorder un client Wi-Fi et vérifier le service

## Parcours

- **Difficulté principale :** Débutant +
- **Durée principale :** 75 min
- **Extension pratique :** 25 min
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

## Atelier pratique GNS3 — Lab 06 : Raccorder un client Wi-Fi et vérifier le service

**Scénario :** Une équipe doit isoler un équipement terminal virtuel (poste, VM, AP ou IoT) dans un VLAN et vérifier son accès au réseau local.

### Topologie et mise en place

1. Créez `VPCS (hôte simulé) — SW1 (IOSvL2)`; pour tester la segmentation, ajoutez un second VPCS sur `Gi0/1`. GNS3 ne fournit pas de radio Wi-Fi, d’hyperviseur/overlay, de téléphone, d’alimentation PoE ni de comportement IoT réel : ici le VPCS représente seulement un hôte Ethernet.
2. Sur le terminal VPCS, affectez `ip 192.0.2.10/24` (et `.20/24` au second), puis `show ip`. Utilisez les ports d’accès qui correspondent aux nœuds.

### Configuration IOS / VPCS

```ios
SW1# configure terminal
SW1(config)# vlan 30
SW1(config-vlan)# name TERMINAUX-LAB
SW1(config)# interface gi0/0
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 30
SW1(config-if)# no shutdown
SW1(config)# end
```

`show vlan brief` doit associer `Gi0/0` au VLAN 30; `show mac address-table dynamic` apprend le MAC après le ping. Deux hôtes du VLAN 30 communiquent sans routage.

### Dépannage et remise à zéro

Dépannage : confirmez port/VLAN/adresse et que les deux hôtes sont dans le même sous-réseau. Retirez le câble virtuel et le VLAN de test, ou restaurez le projet sauvegardé; n’interprétez pas ce test comme validation de Wi-Fi/PoE.
