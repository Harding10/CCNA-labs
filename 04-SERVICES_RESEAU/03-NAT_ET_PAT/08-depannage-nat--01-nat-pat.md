**Niveau de difficulté : Intermédiaire**

# Lab 02 — NAT/PAT

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette GNS3 isolée, PC-A (`192.0.2.10/24`) accède au réseau de test via R1 (`10.0.0.1/30`) ; la mission porte sur « nat/pat et d'observer les traductions sur R1 ».

## Mission

- **Difficulté :** intermédiaire · **Durée :** 45–60 min
- **Scénario :** deux postes privés doivent atteindre un serveur HTTP externe simulé. Configurez PAT sur R1, observez les sessions simultanées, puis comparez avec la règle désactivée.
- **Matériel :** Packet Tracer ou GNS3, routeur IOS, deux postes et serveur de test. Topologie sans pont vers Internet.

## Topologie et adressage

`PC1, PC2 — S1 — R1 G0/0 (inside) / G0/1 (outside) — R2 — serveur`

| Équipement | Adresse |
|---|---|
| LAN interne | `192.168.20.0/24` |
| R1 G0/0 | `192.168.20.1/24` |
| Lien R1–R2 | `198.51.100.0/24` |
| R1 G0/1 / R2 G0/0 | `198.51.100.1/24` / `198.51.100.2/24` |
| Réseau serveur | `203.0.113.0/24` |
| R2 G0/1 / serveur HTTP | `203.0.113.1/24` / `203.0.113.10/24`, passerelle `.1` |
| PC1 / PC2 | `192.168.20.10/24`, `.11/24`, passerelle `.1` |

## Manipulations

1. Construisez les trois segments, configurez les adresses et ajoutez sur R1 une route par défaut via `198.51.100.2`. Vérifiez les voisins directement connectés et le serveur depuis R2.
2. Configurez PAT sur R1.
3. Lancez des requêtes HTTP simultanées depuis les deux postes et relevez les traductions.
4. Supprimez les sessions dynamiques; générez une nouvelle requête et vérifiez la recréation.
5. Retirez la règle PAT et retestez : R2 n'a pas de route de retour vers `192.168.20.0/24`, la réponse doit échouer.

## Configuration Cisco IOS complète

```text
enable
configure terminal
interface GigabitEthernet0/0
 description LAN-LAB-INSIDE
 ip address 192.168.20.1 255.255.255.0
 ip nat inside
 no shutdown
exit
interface GigabitEthernet0/1
 description SERVEUR-LAB-OUTSIDE
 ip address 198.51.100.1 255.255.255.0
 ip nat outside
 no shutdown
exit
ip route 0.0.0.0 0.0.0.0 198.51.100.2
ip access-list standard NAT-LAB
 permit 192.168.20.0 0.0.0.255
exit
ip nat inside source list NAT-LAB interface GigabitEthernet0/1 overload
end
```

Configurez R2 dans Packet Tracer/GNS3 :

```text
enable
configure terminal
interface GigabitEthernet0/0
 description VERS-R1
 ip address 198.51.100.2 255.255.255.0
 no shutdown
exit
interface GigabitEthernet0/1
 description RESEAU-SERVEUR
 ip address 203.0.113.1 255.255.255.0
 no shutdown
end
```

Dans Packet Tracer, mettez le serveur en statique `203.0.113.10/24`, passerelle `203.0.113.1`, activez **Services > HTTP**. Les deux PC peuvent être configurés en statique comme ci-dessus ou recevoir leur adressage d'un pool DHCP du lab précédent.

Dans GNS3, attribuez `203.0.113.10/24` au serveur Linux avec route par défaut via `203.0.113.1`, puis lancez HTTP local :

```sh
mkdir -p "$HOME/nat-web"
printf 'NAT-PAT lab OK\n' > "$HOME/nat-web/index.html"
cd "$HOME/nat-web"
python3 -m http.server 8080 --bind 203.0.113.10
```

Ne configurez pas de route vers le LAN interne sur R2 : le lab vérifie que PAT rend les clients joignables comme l'adresse externe de R1.

## Tests, correction et critères de réussite

Vérifier sur R1 :

```text
show ip route
ping 198.51.100.2
```

Vérifier sur R2 `ping 203.0.113.10` avant de lancer les tests depuis les PC.

Depuis chaque poste GNS3/Linux :

```sh
curl http://203.0.113.10/
```

Pour le serveur Linux qui écoute sans privilèges sur le port 8080, utiliser `curl http://203.0.113.10:8080/`.
Dans Packet Tracer, ouvrir **Desktop > Web Browser** sur chaque PC et saisir `http://203.0.113.10/`.

Sur R1, pendant les requêtes :

```text
show ip nat translations
show ip nat statistics
show access-lists NAT-LAB
show ip route
```

Tester la remise à zéro en mode privilégié :

```text
clear ip nat translation *
```

La table est vide après effacement; relancer `curl` pour recréer des entrées. Pour le test sans NAT :

```text
configure terminal
no ip nat inside source list NAT-LAB interface GigabitEthernet0/1 overload
end
```

Réactivez ensuite la commande PAT originale.

## Variante de traduction statique (facultative)

Sur un équipement de lab seulement, traduire un hôte privé `192.168.20.50` vers une adresse libre du segment simulé :

```text
configure terminal
ip nat inside source static 192.168.20.50 198.51.100.50
end
show ip nat translations
```

Testez depuis le segment externe contrôlé, puis retirez la règle :

```text
configure terminal
no ip nat inside source static 192.168.20.50 198.51.100.50
end
```

Ne reliez jamais cette variante à une adresse ou un service public.

## Dépannage et remise à zéro

Vérifiez les routes et les rôles inside/outside avec `show ip interface brief`, puis `show ip nat statistics` et `show ip nat translations`. Générer un nouveau ping depuis le VPCS actualise les traductions; si rien n'apparaît, contrôlez l'ACL, le sens de l'interface et la route par défaut. Restaurez le snapshot pour effacer les traductions et la configuration de test.
