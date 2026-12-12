# 5. Sécurité — parcours 100 % TP

Parcours de configuration et de validation, exclusivement sur du matériel ou des simulateurs isolés. Chaque fiche fournit un scénario, une topologie, une configuration de référence, des vérifications positives et négatives et une remise à zéro. Les adresses de documentation et les secrets temporaires sont réservés au lab ; ne connectez pas ces configurations à un réseau tiers ou de production.

Suivre l’ordre proposé : sécuriser d’abord l’accès de gestion, puis contrôler les flux, protéger la couche 2 et les WLAN, enfin mettre en place AAA et un tunnel entre sites.

| Ordre | Lab | Sujet / prérequis |
|---|---|---|
| 1 | [01 — Durcissement des équipements](./01-durcissement.md) | Compte local, SSHv2, VTY et console |
| 2 | [02 — ACL IPv4](./02-acl-ipv4.md) | Filtrage standard/étendu et sens d’application |
| 3 | [03 — Sécurité de couche 2](./03-securite-couche-2.md) | Port-security, PortFast/BPDU Guard, DHCP snooping et DAI |
| 4 | [05 — Sécurité WLAN](./05-securite-wlan.md) | SSID, authentification, VLAN invités et ACL IOS |
| 5 | [06 — AAA en pratique](./06-menaces-aaa.md) | Authentification, autorisation, accounting et panne serveur |
| 6 | [04 — Tunnel VPN IPsec site-à-site](./04-vpn-site-a-site.md) | IKEv2/IPsec VTI dans GNS3 ; vérifier la compatibilité des images |

**Compatibilité :** les syntaxes IOS/IOS XE, les fonctions disponibles et les licences diffèrent selon les équipements et images. Les exemples sont à valider avec `?` et les guides de la version utilisée. En particulier, Packet Tracer ne prend pas systématiquement en charge les tunnels IKEv2/VTI ; le lab VPN décrit une configuration IOS XE représentative pour une image GNS3 compatible.
