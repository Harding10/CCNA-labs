# CCNA 200-301 — parcours de laboratoires

Ce dépôt organise les travaux pratiques par domaines du CCNA, puis par notion.
Chaque compétence dispose d'un dossier de thème avec un index lisible et ses
fiches directement accessibles. Les énoncés et corrigés intégrateurs restent
séparés lorsqu'ils nécessitent un parcours commun.

## Parcours

1. [Fondamentaux et connectivité](./01-FONDAMENTAUX_ET_CONNECTIVITE/)
2. [Commutation et accès réseau](./02-COMMUTATION_ET_ACCES_RESEAU/)
3. [Routage IPv4](./03-ROUTAGE_IPV4/)
4. [Services réseau](./04-SERVICES_RESEAU/)
5. [Sécurité réseau](./05-SECURITE_RESEAU/)
6. [Exploitation et supervision](./06-EXPLOITATION_ET_SUPERVISION/)
7. [Wi-Fi et infrastructures modernes](./07-WIFI_ET_INFRASTRUCTURES_MODERNES/)
8. [Automatisation et IA](./08-AUTOMATISATION_ET_IA/)
9. [IPv6](./09-IPV6/)

Consultez la [feuille de route](./FEUILLE_DE_ROUTE.md), le [programme de
référence](./PROGRAMME_OFFICIEL_CCNA_V2.md) et le [suivi de progression](./SUIVI_DE_PROGRESSION.md).

## Premiers labs

- [Premier ping local](./01-FONDAMENTAUX_ET_CONNECTIVITE/07-ARP_ET_ICMP/04-ping--01-ping-local.md)
- [Ping vers une passerelle](./01-FONDAMENTAUX_ET_CONNECTIVITE/06-PASSERELLE_ET_CONNECTIVITE/03-connectivite-distante--01-ping-passerelle.md)
- [VLAN et trunk 802.1Q](./02-COMMUTATION_ET_ACCES_RESEAU/03-TRUNK_802_1Q/02-configuration-trunk--01-vlan-trunks.md)
- [VTP](./02-COMMUTATION_ET_ACCES_RESEAU/04-VTP/01-vtp-et-dtp--01-vtp-vlan-trunks.md)
- [DHCP simple](./04-SERVICES_RESEAU/01-DHCPV4/01-pool-dhcp--01-dhcp-simple.md)
- [ACL IPv4](./05-SECURITE_RESEAU/01-ACL_IPV4/02-acl-etendue--01-acl-ipv4.md)

Les laboratoires sont destinés à Packet Tracer, GNS3 ou à des environnements
locaux explicitement décrits. N'exécutez les tests de sécurité que dans une
maquette isolée ou un environnement pour lequel vous avez une autorisation.

## Niveaux et déroulement des travaux pratiques

Les fiches indiquent leur difficulté et commencent par un scénario concret.
Elles guident ensuite la réalisation de la topologie, la configuration des
équipements Cisco, les vérifications et, lorsque c'est pertinent, le dépannage
et le retour à l'état initial.

- **Junior** : premières configurations guidées, un équipement ou un réseau
  local simple.
- **Intermédiaire** : plusieurs équipements, VLAN, routage ou services, avec
  interprétation des sorties.
- **Avancé** : scénarios intégrés, dépannage, sécurité ou automatisation; le
  diagnostic et la validation sont à justifier.

GNS3 peut être utilisé pour les travaux pratiques avec des équipements Cisco
IOS/IOSv/IOSvL2 compatibles et des hôtes VPCS. Les fonctionnalités dépendent
des images disponibles : chaque fiche doit signaler les limites éventuelles
et proposer une vérification réaliste pour son sujet. Les fiches de lab restent
orientées Cisco/GNS3 : ne pas remplacer le scénario par une alternative locale
Linux; si un sujet ne peut pas être simulé dans GNS3, préciser cette limite et
proposer une observation ou simulation cohérente. N'utilisez que des images
Cisco obtenues et utilisées conformément à leurs conditions de licence.

Les README des domaines et des thèmes servent d'index. Évitez les README dans
un sous-dossier qui ne font que répéter un lien déjà disponible dans l'index
parent; gardez-les lorsqu'ils apportent des consignes ou un repère de navigation
qui manque à cet index.

## Autres ressources

- [Topologie VTP](./image/05-lab.png)
- [Dépôt GitHub](https://github.com/Harding10/CCNA-labs)
