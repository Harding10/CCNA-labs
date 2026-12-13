**Niveau de difficulté : Intermédiaire**

# Relayer DHCP entre deux sous-réseaux Cisco

## Scénario et objectif

Le serveur DHCP est dans un sous-réseau différent des clients. Configurez
`ip helper-address` sur le routeur de passerelle et vérifiez qu’un VPCS
obtient un bail du pool distant.

## Rappel minimal

Les broadcasts DHCP d’un client ne traversent pas un routeur. Le relais
reçoit la requête sur l’interface client, l’envoie au serveur en unicast et
indique le sous-réseau client pour que le serveur choisisse le bon pool.

## Matériel, topologie et plan d’adressage

GNS3 avec deux routeurs IOSv (R1 relais, R2 serveur DHCP), deux switches
IOSvL2 et un VPCS. Packet Tracer peut utiliser un Server-PT comme serveur.
Projet isolé uniquement.

```text
R2 (serveur DHCP) — SW1 — R1 G0/0
                              G0/1 — SW2 — PC-A (VPCS)
```

| Équipement | Adresse |
|---|---|
| R2 G0/0 | `192.0.2.10/24` |
| R1 G0/0 côté serveur | `192.0.2.1/24` |
| R1 G0/1 côté clients | `198.51.100.1/24` |
| Pool client | `198.51.100.100–198.51.100.149/24` |
| Passerelle annoncée | `198.51.100.1` |

Les préfixes sont réservés à la documentation; ne connectez pas la
maquette à un réseau externe.
Dans Packet Tracer, utilisez un PC via **Desktop > IP Configuration** et
un Server-PT via **Services > DHCP**; `ip dhcp` est la commande VPCS propre
à GNS3. Les commandes IOS s’appliquent aux routeurs simulés qui les prennent
en charge.

## Étapes et configuration IOS

1. Configurez les interfaces :
   ```ios
   R1(config)# interface g0/0
   R1(config-if)# ip address 192.0.2.1 255.255.255.0
   R1(config-if)# no shutdown
   R1(config)# interface g0/1
   R1(config-if)# ip address 198.51.100.1 255.255.255.0
   R1(config-if)# ip helper-address 192.0.2.10
   R1(config-if)# no shutdown
   R2(config)# interface g0/0
   R2(config-if)# ip address 192.0.2.10 255.255.255.0
   R2(config-if)# no shutdown
   ```
2. Sur R2, créez le pool distant et une route de retour vers le réseau
   client :
   ```ios
   R2(config)# ip dhcp excluded-address 198.51.100.1 198.51.100.99
   R2(config)# ip dhcp excluded-address 198.51.100.150 198.51.100.254
   R2(config)# ip dhcp pool CLIENTS-LAB
   R2(dhcp-config)# network 198.51.100.0 255.255.255.0
   R2(dhcp-config)# default-router 198.51.100.1
   R2(dhcp-config)# end
   R2# configure terminal
   R2(config)# ip route 198.51.100.0 255.255.255.0 192.0.2.1
   R2(config)# end
   ```
3. Vérifiez les liens avec `show ip interface brief` sur les deux routeurs
   et `show ip route` sur R2.
4. Sur PC-A, lancez `ip dhcp`, puis `show ip`. Le bail attendu est dans
   `.100–.149/24` avec passerelle `.1`. Sur R2, relevez
   `show ip dhcp binding` et `show ip dhcp pool`.
5. Pour prouver le rôle du relais, retirez temporairement
   `ip helper-address 192.0.2.10` de R1 G0/1, renouvelez le bail dans VPCS
   et observez l’échec. Rétablissez le helper et relancez `ip dhcp`.

### Variante Packet Tracer avec Server-PT

Remplacez R2 par Server-PT à `192.0.2.10/24`, passerelle
`192.0.2.1`. Dans **Services > DHCP**, mettez le service sur **On**, nommez
le pool `CLIENTS-LAB`, saisissez la passerelle `198.51.100.1`, l’adresse de
départ `198.51.100.100`, le masque `255.255.255.0` et 50 utilisateurs, puis
cliquez **Add/Save** selon la version. Gardez R1 G0/1 configuré avec
`ip helper-address 192.0.2.10`; dans PC-A, choisissez DHCP. La route de
retour est la passerelle statique du serveur `192.0.2.1`. Pour la panne
contrôlée, retirez/restaurez le helper sur R1 comme à l’étape 5.
Vérifiez le bail dans **Services > DHCP** et avec `ipconfig` sur le PC.

## Résultat attendu et livrable

Le client reçoit une adresse du pool distant uniquement avec le helper
configuré et une route de retour valide. Remettez le schéma, les sorties
`show ip interface brief`, `show ip route`, `show ip dhcp binding` et les
résultats avant/après retrait du helper.

## Dépannage et remise à zéro

Vérifiez helper sur la bonne interface, pool et exclusions, connectivité
entre R1 et R2, route de retour et VLAN de PC-A. Réinitialisez le bail de
VPCS avec `ip dhcp`, retirez `ip helper-address` et la route de test si
nécessaire, puis arrêtez la maquette. N’utilisez aucun serveur DHCP ou
réseau de production.

## Limites de Packet Tracer et GNS3

Selon l’image IOS, certains compteurs DHCP ou commandes de diagnostic
peuvent différer. Packet Tracer peut fournir un service DHCP par Server-PT;
GNS3 utilise ici le pool IOS de R2. Notez le comportement effectivement
affiché et n’inférez pas une panne si une commande n’est pas implémentée.
