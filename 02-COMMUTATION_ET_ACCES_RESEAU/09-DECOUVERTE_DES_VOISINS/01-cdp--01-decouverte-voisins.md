**Niveau de difficulté : Junior**

# TP 05 — Découverte de voisins CDP et LLDP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

- **Niveau / durée :** débutant, 40 min
- **Outils :** Packet Tracer ou GNS3, trois équipements Cisco IOS
- **But :** identifier les liaisons par CDP puis LLDP, désactiver les annonces
  sur un lien et les rétablir.

## Topologie

```text
R1 G0/0 -------- S1 Gi0/1 -------- S2 Gi0/1
```

Les interfaces sont directement raccordées; aucun adressage IP n’est requis.
Utilisez une liaison série console vers chaque équipement pour configurer les
noms si nécessaire. Remplacez les ports selon le modèle.

## Réalisation

Attribuez des noms distincts aux trois équipements :

```text
enable
configure terminal
hostname R1
end
```

Répétez avec `hostname S1` et `hostname S2` sur les équipements correspondants.
Sur chacun, vérifiez l’état CDP; s’il est désactivé globalement, activez-le.
Activez aussi LLDP si l’image le prend en charge :

```text
show cdp
show cdp neighbors
show cdp neighbors detail
configure terminal
cdp run
lldp run
end
```

Attendez les annonces puis relevez séparément les voisins :

```text
show cdp neighbors
show cdp neighbors detail
show lldp neighbors
show lldp neighbors detail
```

Résultat attendu : R1 découvre S1; S1 découvre R1 et S2; S2 découvre S1.
Associez pour chaque ligne le nom, l’interface locale, le port distant et le
protocole. La découverte d’un voisin ne requiert pas de ping.

## Panne contrôlée et correction

Sur S1, désactivez CDP et l’émission/réception LLDP sur son lien vers S2 :

```text
configure terminal
interface gigabitEthernet 0/1
 no cdp enable
 no lldp transmit
 no lldp receive
end
```

Attendez l’expiration des annonces puis relancez les commandes `show` sur S1
et S2. Le voisin S2 doit disparaître des listes correspondantes; le lien
physique reste actif. Certaines images IOS ne prennent pas en charge LLDP ou
ses commandes par interface : réalisez et consignez alors le test CDP seulement.

Rétablissez les annonces sur S1 :

```text
configure terminal
interface gigabitEthernet 0/1
 cdp enable
 lldp transmit
 lldp receive
end
```

Après la prochaine annonce, S1 et S2 doivent redécouvrir leur voisin. Si CDP
reste absent, vérifiez `show cdp`, `cdp run` en configuration globale et
l’interface. Pour LLDP, vérifiez `show lldp` et `lldp run`.

## Validation à conserver

- [ ] Tableau des voisins relevé séparément pour CDP et LLDP.
- [ ] S2 disparaît après désactivation sur le lien, puis réapparaît après
  restauration.
- [ ] Ports locaux/distants et fonction réellement prise en charge consignés.

## Atelier pratique GNS3 — TP 05 : Découverte de voisins CDP et LLDP


**Scénario :** Documentez un lien direct entre deux équipements Cisco/IOSv avant d’ajouter d’autres segments.

### Topologie et mise en place

1. Ajoutez `R1 (IOSv) — SW1 (IOSvL2)` sur `Gi0/0`; lancez les consoles et repérez les interfaces avec `show ip interface brief` / `show interfaces status`.
2. Activez le protocole étudié et assurez-vous que les annonces ne sont pas désactivées sur ce lien.

### Configuration IOS / VPCS

```ios
R1(config)# cdp run
SW1(config)# cdp run
```

`show cdp neighbors` doit afficher le voisin et le port; `show cdp neighbors detail` expose les informations annoncées.

### Dépannage et remise à zéro

Dépannage : même lien actif, commandes globales/port non désactivées, puis attendez quelques secondes et vérifiez `show interfaces`. Désactivez l’annonce avec `no lldp run` ou `no cdp run` si la maquette le nécessite.
