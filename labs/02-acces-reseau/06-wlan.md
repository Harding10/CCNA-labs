# TP 06 — WLAN : association, WPA2 et DHCP

- **Niveau / durée :** intermédiaire, 60 min
- **Outil requis pour l’exercice radio :** Cisco Packet Tracer
- **But :** configurer un SSID protégé, associer deux clients, vérifier DHCP et
  reproduire un échec d’authentification.

## Topologie et adressage

Dans Packet Tracer, placez un routeur sans-fil **WRT300N** et deux laptops
compatibles Wi-Fi (par défaut ou avec module sans-fil installé). Aucun câble
n’est nécessaire côté clients.

```text
Laptop-A )))             ((( WRT300N )))             ((( Laptop-B
                SSID CCNA-LAB — WPA2-Personal
```

Paramètres LAN : routeur `192.0.2.1/24`; DHCP activé, première adresse
`192.0.2.100`, au moins 20 clients; DNS non requis. Les deux clients doivent
recevoir des adresses distinctes dans ce /24 et la passerelle `192.0.2.1`.
Utilisez une clé temporaire propre au lab; ne la mettez pas dans un compte
rendu ou un dépôt.

## Configuration du WRT300N dans Packet Tracer

1. Ouvrez **GUI > Setup > Basic Setup**. Réglez l’adresse locale sur
   `192.0.2.1`, le masque `255.255.255.0`, activez le serveur DHCP et réglez
   l’adresse de départ sur `192.0.2.100` avec une capacité d’au moins deux baux.
   Enregistrez les paramètres.
2. Ouvrez **GUI > Wireless > Basic Wireless Settings**. Configurez le SSID
   `CCNA-LAB` et activez sa diffusion.
3. Ouvrez **GUI > Wireless > Wireless Security**. Sélectionnez **WPA2 Personal**
   (ou WPA2-PSK), **AES**, puis saisissez une clé temporaire.
4. Sur chaque laptop, ouvrez **Desktop > PC Wireless**, sélectionnez
   `CCNA-LAB`, saisissez la même clé et connectez-vous. Dans **Desktop > IP
   Configuration**, choisissez DHCP.
5. Vérifiez sur les deux laptops le SSID associé, l’adresse IPv4, le masque et
   la passerelle. Les baux doivent être distincts.

Les intitulés GUI peuvent varier légèrement selon la version de Packet Tracer.
Si les laptops n’ont pas d’interface radio : éteignez le laptop, installez un
module Wi-Fi compatible dans l’emplacement réseau, puis rallumez-le.

## Tests et panne contrôlée

Depuis chaque laptop, dans **Desktop > Command Prompt** :

```text
ipconfig
ping 192.0.2.1
ping <adresse-de-l-autre-laptop>
```

Remplacez le dernier argument par l’IP reçue par l’autre laptop. Les deux
clients doivent joindre la passerelle et normalement se joindre entre eux.
Si l’ICMP entre clients est filtré par la version simulée, consignez le ping
vers la passerelle et l’état d’association de chaque client.

**Injecter la panne :** sur Laptop-B, oubliez/déconnectez le réseau, puis
essayez d’associer le SSID avec une clé erronée. L’association/authentification
doit échouer et aucun bail de ce WLAN ne doit être obtenu. Reconnectez-vous
avec la clé configurée et choisissez DHCP; l’association, le bail et le ping
doivent revenir.

Diagnostic si le SSID n’apparaît pas : radio active et SSID diffusé. Si le SSID
apparaît mais refuse la connexion : vérifier la clé et WPA2. Si le client est
associé sans adresse : vérifier DHCP et le LAN du routeur sans-fil.

## Si le TP est lancé dans GNS3

GNS3 ne simule généralement ni l’onde radio ni l’association réelle d’un client
Wi-Fi. Pour réaliser **ce TP d’association**, ouvrez le scénario ci-dessus dans
Packet Tracer : c’est la solution de simulation prévue, et non une fonction à
supposer disponible dans GNS3.

Pour conserver une topologie GNS3, le seul remplacement pratique est un vrai
point d’accès autonome relié à un Cloud GNS3 par une interface Ethernet dédiée,
sur un réseau de laboratoire isolé; utilisez ensuite deux clients Wi-Fi réels
et configurez SSID/WPA2/DHCP sur le matériel. Cette variante teste le matériel
réel, pas la radio dans GNS3. Ne reliez pas le Cloud à un réseau de production
ou à un Wi-Fi partagé.

## Validation à conserver

- [ ] Deux clients associés à `CCNA-LAB`, WPA2/AES, adresses DHCP distinctes.
- [ ] Ping passerelle réussi depuis les deux clients.
- [ ] Mauvaise clé testée; reconnexion avec clé correcte et DHCP rétablis.
- [ ] Dans GNS3, variante matérielle isolée utilisée ou exercice radio réalisé
  dans Packet Tracer.

