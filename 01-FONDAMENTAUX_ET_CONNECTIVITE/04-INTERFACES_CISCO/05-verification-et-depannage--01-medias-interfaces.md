**Niveau de difficulté : Junior**

# Diagnostiquer l’état d’une interface Cisco simulée

## Scénario

PC1 ne joint plus PC2. Distinguez une perte de lien simulée d’un port arrêté
administrativement, puis confirmez le rétablissement dans Packet Tracer ou
GNS3. Aucun câble ou équipement réel ne doit être manipulé.

## Rappel minimal

`show interfaces status` donne un aperçu du port; `show interfaces
<interface>` fournit état, vitesse/duplex et compteurs selon la plateforme.
Un port administrativement arrêté n’a pas le même état qu’un port sans lien.
Un état `up` ne garantit pas la connectivité IP.

## Matériel, topologie et adressage

Packet Tracer ou GNS3 avec deux PC/VPCS et deux switches Cisco simulés :
`PC1 — SW1 — SW2 — PC2`. Utilisez un même VLAN et le réseau
`192.0.2.0/24`; PC1 `.10`, PC2 `.20`. Maquette isolée, sans connexion
externe.

## Étapes

1. Câblez la topologie, configurez les deux IP et confirmez
   `ping 192.0.2.20`. Sur SW1, identifiez les ports réellement utilisés :
   ```ios
   SW1# show interfaces status
   SW1# show interfaces gi0/1
   SW1# show ip interface brief
   ```
2. Dans Packet Tracer/GNS3, déconnectez uniquement le câble virtuel PC1–SW1.
   Attendez quelques secondes, relancez `show interfaces status` et notez
   l’état; reconnectez le lien et confirmez le ping.
3. Sur le port d’accès de PC1, simulez une panne administrative :
   ```ios
   SW1(config)# interface gi0/1
   SW1(config-if)# shutdown
   SW1# show interfaces status
   SW1# show interfaces gi0/1
   ```
   Puis rétablissez-le :
   ```ios
   SW1(config)# interface gi0/1
   SW1(config-if)# no shutdown
   SW1# show interfaces status
   ```
4. Après quelques pings, relevez les compteurs avec `show interfaces
   gi0/1`. Notez si l’image expose vitesse et duplex; n’imposez pas de
   valeurs pour créer artificiellement une panne.
5. Si Packet Tracer propose un choix de média, relevez les options affichées
   pour le modèle simulé. Ne concluez pas à la catégorie, au brochage, à la
   portée ou à l’intégrité physique d’un câble.

## Résultat attendu et livrable

Le câble virtuel déconnecté et le port `shutdown` produisent des états
distincts dans la mesure où l’image les expose; `no shutdown` et le
raccordement rétablissent le ping. Remettez les ports utilisés, les sorties
avant/après, les compteurs, le diagnostic et une capture de l’état simulé.

| Observation | Indice à vérifier |
|---|---|
| `connected` / `up` | Tester ensuite VLAN et IP |
| `notconnect` / `down` | Vérifier le câble virtuel et les deux ports |
| `disabled` / `administratively down` | Examiner l’état administratif |
| Erreurs visibles | Relever compteurs et limites de l’image |

## Dépannage et remise à zéro

Adaptez `Gi0/1` au nom relevé dans `show interfaces status`. Vérifiez le
port aux deux extrémités, le VLAN et l’état administratif. Rebranchez le
câble virtuel, exécutez `no shutdown`, relancez le ping et arrêtez la
maquette. Packet Tracer/GNS3 ne mesurent ni signal, ni qualité du média, ni
compteurs physiques réels; n’effectuez aucune manipulation sur un réseau
en service.
