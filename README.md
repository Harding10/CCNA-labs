# CCNA 200-301 — parcours de laboratoires

Projet personnel de préparation au CCNA 200-301 v2.0, organisé selon les
domaines du blueprint Cisco pour apprendre et réviser les notions réseau à
travers des travaux pratiques guidés. Consultez le
[référentiel de préparation](./PROGRAMME_OFFICIEL_CCNA_V2.md) pour retrouver
les objectifs numérotés et les dossiers associés.

**Auteur : JEREMIE HARDING**

## Bien commencer

1. Choisissez un domaine dans le [parcours CCNA](#parcours-ccna).
2. Ouvrez le README du domaine, puis celui du thème qui vous intéresse.
3. Suivez l'énoncé du lab : scénario, topologie, configuration et vérifications.
4. Consultez le corrigé après avoir essayé de réaliser le lab.

Pour planifier l'apprentissage, consultez la [feuille de route](./FEUILLE_DE_ROUTE.md),
le [programme de référence](./PROGRAMME_OFFICIEL_CCNA_V2.md) et le
[suivi de progression](./SUIVI_DE_PROGRESSION.md).

## Parcours CCNA

1. [Fondamentaux et connectivité](./01-FONDAMENTAUX_ET_CONNECTIVITE/)
2. [Commutation et accès réseau](./02-COMMUTATION_ET_ACCES_RESEAU/)
3. [Routage IPv4](./03-ROUTAGE_IPV4/)
4. [Services réseau](./04-SERVICES_RESEAU/)
5. [Sécurité réseau](./05-SECURITE_RESEAU/)
6. [Exploitation et supervision](./06-EXPLOITATION_ET_SUPERVISION/)
7. [Wi-Fi et infrastructures modernes](./07-WIFI_ET_INFRASTRUCTURES_MODERNES/)
8. [Automatisation et IA](./08-AUTOMATISATION_ET_IA/)
9. [IPv6](./09-IPV6/)

### Quelques labs pour démarrer

- [Premier ping local](./01-FONDAMENTAUX_ET_CONNECTIVITE/07-ARP_ET_ICMP/04-ping--01-ping-local.md)
- [Ping vers une passerelle](./01-FONDAMENTAUX_ET_CONNECTIVITE/06-PASSERELLE_ET_CONNECTIVITE/03-connectivite-distante--01-ping-passerelle.md)
- [VLAN et trunk 802.1Q](./02-COMMUTATION_ET_ACCES_RESEAU/03-TRUNK_802_1Q/02-configuration-trunk--01-vlan-trunks.md)
- [DHCP simple](./04-SERVICES_RESEAU/01-DHCPV4/01-pool-dhcp--01-dhcp-simple.md)
- [ACL IPv4](./05-SECURITE_RESEAU/01-ACL_IPV4/02-acl-etendue--01-acl-ipv4.md)

## Niveaux de difficulté

Chaque lab affiche son niveau dès la première ligne et présente un scénario
adapté à la difficulté.

- **Junior** : premières configurations guidées et réseau local simple.
- **Intermédiaire** : plusieurs équipements, VLAN, routage ou services; il faut
  interpréter les résultats des commandes.
- **Avancé** : scénarios intégrés, dépannage, sécurité ou automatisation; le
  diagnostic et les validations sont à justifier.

## Environnements et sécurité

Les travaux pratiques sont conçus pour Packet Tracer ou GNS3, selon les
fonctionnalités disponibles dans les images utilisées. Les fiches décrivent
les limites de simulation lorsqu'il y en a et proposent des vérifications
adaptées. N'utilisez que des images Cisco obtenues et utilisées conformément à
leurs conditions de licence.

Réalisez les tests de sécurité uniquement dans une maquette isolée ou dans un
environnement pour lequel vous avez une autorisation.

## Ressources

- [Topologie VTP](./image/05-lab.png)
- [Dépôt GitHub](https://github.com/Harding10/CCNA-labs)
