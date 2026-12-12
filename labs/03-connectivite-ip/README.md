# 3. Connectivité IP — parcours de labs

Parcours pratique progressif : monter les topologies, configurer les
équipements IOS, vérifier les chemins aller/retour, injecter une panne
contrôlée puis la corriger. Prévoir Packet Tracer ou des équipements/images
Cisco IOS compatibles; chaque fiche précise le matériel et les commandes.
Les préfixes `2001:db8::/32` sont réservés à la documentation et aux labs.

| Lab | Sujet |
|---|---|
| [01 — Tables de routage](./01-tables-routage.md) | **Débutant · 60–75 min.** Monter un triangle, lire C/L/S, observer le préfixe le plus long et réparer une route spécifique. |
| [02 — Routes statiques](./02-routes-statiques.md) | **Intermédiaire · 75–90 min.** Configurer routes spécifiques, défaut et routes flottantes; tester la coupure du chemin principal et le retour. |
| [03 — OSPFv2](./03-ospfv2.md) | **Intermédiaire · 90 min.** Former les adjacences d’un triangle, vérifier routes/coûts, provoquer puis réparer un défaut de zone. |
| [04 — Routage IPv6](./04-routage-ipv6.md) | **Intermédiaire · 60–75 min.** Activer IPv6, configurer des routes statiques et tester la perte/réparation d’une route. |
| [05 — HSRP](./05-redondance-passerelle.md) | **Avancé · 75–90 min.** Configurer réellement HSRP sur une image Cisco supportée et vérifier la bascule de passerelle. |
| [06 — Diagnostic de connectivité](./06-diagnostic-connectivite.md) | **Avancé · 90–120 min.** Dépanner cinq pannes contrôlées en suivant les couches et valider le trafic dans les deux sens. |

**Progression :** terminer 01 avant 02 pour consolider lecture de table et
next-hop; réaliser 03 après les routes statiques; passer à 04 pour travailler
la famille IPv6; faire 05 après maîtrise VLAN/passerelle; terminer par 06,
qui réutilise adressage, routes aller-retour et dépannage de couche 2.
