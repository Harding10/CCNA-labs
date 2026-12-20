**Niveau de difficulté : Intermédiaire**

# Lab — Lire et réinitialiser la table des traductions NAT

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, PC-A (`192.0.2.10/24`) accède au réseau de test via R1 (`10.0.0.1/30`) ; la mission porte sur « lire et réinitialiser la table des traductions nat et d'observer les traductions sur R1 ».

## Objectifs

- Lire inside-local, inside-global, outside-local et outside-global.
- Générer plusieurs sessions PAT et relier les entrées aux flux clients.
- Utiliser les commandes de supervision sans confondre table vide et panne.

## Prérequis

Deux routeurs IOS, deux clients et un serveur HTTP de test dans une maquette
isolée. Les adresses utilisées ne doivent pas être connectées à Internet.

## Topologie et adressage

```text
PC1 192.168.20.10, PC2 .11 ── R1 G0/0 .1
                                  R1 G0/1 198.51.100.1 ─ R2 .2
                                                               R2 LAN 203.0.113.1 ─ HTTP .10
```

Configurez PC1/PC2 en `192.168.20.10/24` et `.11/24`, passerelle
`192.168.20.1`; le serveur HTTP en `203.0.113.10/24`, passerelle
`203.0.113.1`. Configurez R2 :

```text
enable
configure terminal
interface GigabitEthernet0/0
 ip address 198.51.100.2 255.255.255.0
 no shutdown
exit
interface GigabitEthernet0/1
 ip address 203.0.113.1 255.255.255.0
 no shutdown
end
```

Activez HTTP sur le serveur. Configurez les interfaces R1 selon l’adressage
et ajoutez sa route par défaut via `198.51.100.2` avant la règle PAT.

## Configuration et manipulations

Après avoir configuré les interfaces de R1, classez G0/0 inside et G0/1
outside, puis appliquez :

```text
ip access-list standard TABLE-LAB
 permit 192.168.20.0 0.0.0.255
exit
ip nat inside source list TABLE-LAB interface GigabitEthernet0/1 overload
```

Activez HTTP sur le serveur. Depuis PC1 et PC2, ouvrez une session HTTP et
laissez-la active. Sur R1, observez :

```text
show ip nat translations
show ip nat translations verbose
show ip nat statistics
show access-lists TABLE-LAB
```

Terminez les connexions, exécutez `clear ip nat translation *`, confirmez la
table vide puis régénérez une requête.

## Vérification et résultats attendus

La colonne inside-local identifie les adresses privées des clients; la
inside-global est `198.51.100.1`. L’adresse du serveur distant est
`203.0.113.10`. PAT peut afficher les ports source traduits afin de distinguer
les flux. Les entrées dynamiques expirent et peuvent disparaître avant la
capture; exécutez les commandes pendant une session.

## Dépannage

Si la table est vide, générez d’abord un trafic qui traverse R1 et vérifiez
l’ACL, la route, le service HTTP et les rôles inside/outside. Une traduction
statique peut apparaître même sans session dynamique; ce comportement n’est
pas attendu ici.

## Livrable

Remettez une entrée de traduction annotée, les statistiques avant/après
effacement et l’explication des quatre champs d’adresses NAT.
