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

## Observation complémentaire — responsabilité du service cloud

Cette partie est facultative et ne remplace pas la maquette Cisco. Si le cours
fournit déjà un environnement cloud pédagogique, consultez uniquement sa
fiche de service ou son panneau de détails : relevez qui gère le système
d’exploitation et qui gère l’application. N’ouvrez pas de compte, ne créez
pas de ressource et ne saisissez aucune donnée personnelle. Sans accès
fourni, inscrivez « service cloud non disponible » et comparez les modèles
IaaS/PaaS/SaaS à partir du rappel du cours. Cette observation ne nécessite
aucune commande Linux locale ni modification de poste.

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

## Limites de simulation et remise à zéro

La maquette Packet Tracer est l’environnement principal de ce TP. Elle permet
d’observer association, adressage, DHCP et accès au service dans les limites
des modèles disponibles; elle ne mesure pas un environnement radio réel.
GNS3 ne simulant pas l’association Wi-Fi de ce scénario, n’utilisez pas de
VPCS comme substitut pour conclure sur le SSID, la clé ou la radio. À la fin,
remettez le client en DHCP, rétablissez la clé identique à l’AP et le lien
Ethernet, supprimez les réglages de test et arrêtez la maquette.
