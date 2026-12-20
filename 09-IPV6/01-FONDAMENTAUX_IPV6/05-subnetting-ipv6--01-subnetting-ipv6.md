**Niveau de difficulté : Intermédiaire**

# Lab — Découper un espace IPv6 en sous-réseaux

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

## Fiche

- **Durée :** 45 à 75 minutes
- **Scénario :** Deux LAN du site doivent recevoir des /64 distincts découpés à partir du bloc `2001:db8:1200:ab00::/56`.
- **Objectifs :**
  - calculer des préfixes `/64` inclus dans un bloc parent `/56`;
  - configurer et vérifier les deux sous-réseaux sur un routeur Cisco IOSv;
  - diagnostiquer un préfixe volontairement hors du bloc parent.
- **Prérequis / matériel :** GNS3 avec IOSv et deux VPCS; vérifiez que l’image IOSv prend en charge les commandes IPv6 indiquées.

> Toutes les adresses utilisent `2001:db8::/32`, un bloc réservé aux exemples et laboratoires. Elles ne doivent pas être annoncées ou utilisées comme adressage Internet réel.

## Rappel minimal

Passer de `/56` à `/64` laisse 8 bits pour numéroter les sous-réseaux, soit 256 préfixes `/64`. Dans `2001:db8:1200:ab00::/56`, ces bits sont le dernier octet du quatrième hextet (`00` à `ff`).

## Topologie et adressage (schéma de référence)

```text
VPCS-A ── R1 G0/0      R1 G0/1 ── VPCS-B
LAN-A                              LAN-B
2001:db8:1200:ab01::/64            2001:db8:1200:ab02::/64
```

| Équipement / interface | Adresse IPv6 |
|---|---|
| R1 G0/0 — LAN-A | `2001:db8:1200:ab01::1/64` |
| R1 G0/1 — LAN-B | `2001:db8:1200:ab02::1/64` |
| VPCS-A | `2001:db8:1200:ab01::10/64`, passerelle `2001:db8:1200:ab01::1` |
| VPCS-B | `2001:db8:1200:ab02::10/64`, passerelle `2001:db8:1200:ab02::1` |

## Manipulations exactes

1. Dans GNS3, ajoutez un IOSv R1 et deux VPCS; reliez chaque VPCS à l’interface indiquée. Utilisez uniquement des liens de cette maquette.
2. À partir du bloc parent `2001:db8:1200:ab00::/56`, attribuez deux /64 distincts (ici `ab01` à LAN-A et `ab02` à LAN-B). Justifiez pourquoi les deux appartiennent au /56 parent et ne se chevauchent pas.
3. Configurez les deux interfaces de R1, activez le routage IPv6 et attribuez aux VPCS leurs adresses et passerelles du tableau.
4. Vérifiez les deux routes connectées et les pings vers les passerelles, puis pinguez VPCS-B depuis VPCS-A.
5. Pour observer un préfixe hors bloc, remplacez temporairement sur G0/1 `ab02` par `ac02`; vérifiez qu’il est hors du /56 parent et que le ping vers VPCS-B échoue, puis restaurez `ab02`.

## Mise en œuvre

```text
R1# configure terminal
R1(config)# ipv6 unicast-routing
R1(config)# interface GigabitEthernet0/0
R1(config-if)# ipv6 address 2001:db8:1200:ab01::1/64
R1(config-if)# no shutdown
R1(config-if)# exit
R1(config)# interface GigabitEthernet0/1
R1(config-if)# ipv6 address 2001:db8:1200:ab02::1/64
R1(config-if)# no shutdown
R1(config-if)# end
VPCS-A> ip 2001:db8:1200:ab01::10/64 2001:db8:1200:ab01::1
VPCS-B> ip 2001:db8:1200:ab02::10/64 2001:db8:1200:ab02::1
R1# show ipv6 interface brief
R1# show ipv6 route connected
VPCS-A> ping 2001:db8:1200:ab01::1
VPCS-A> ping 2001:db8:1200:ab02::10
```

Le quatrième hextet du bloc /56 varie sur son dernier octet: les 256 préfixes /64 vont de `2001:db8:1200:ab00::/64` à `2001:db8:1200:abff::/64`. Les LAN de l’exercice utilisent donc deux /64 distincts du bloc annoncé.

## Vérification et résultats attendus

```text
R1# show ipv6 interface brief
R1# show ipv6 route connected
R1# show ipv6 neighbors
VPCS-A> ping 2001:db8:1200:ab01::1
VPCS-A> ping 2001:db8:1200:ab02::10
```

Les deux interfaces sont `up/up`; la table contient exactement les routes connectées `2001:db8:1200:ab01::/64` et `2001:db8:1200:ab02::/64`. VPCS-A atteint sa passerelle puis VPCS-B. Un préfixe hors de la plage `ab00`–`abff` n’appartient pas au /56 parent.

## Panne contrôlée

Sur R1, remplacer temporairement l’adresse G0/1 par `2001:db8:1200:ac02::1/64`. La route LAN-B est alors hors du bloc parent et ne correspond plus à l’adresse de VPCS-B; relever la route connectée et l’échec du ping. Restaurer `2001:db8:1200:ab02::1/64`, puis confirmer que les deux /64 du /56 et le ping sont revenus. Pour annuler la maquette, utiliser `default interface GigabitEthernet0/0` et `default interface GigabitEthernet0/1`.

## À rendre

- calcul expliquant le passage du /56 aux /64 `ab01` et `ab02`;
- tableau d’adressage complété et commandes utilisées;
- preuves `show ipv6 route connected` et pings avant, pendant et après la panne;
- une phrase expliquant pourquoi une adresse link-local ne remplace pas l’adresse globale de ce plan.

## Atelier GNS3 IOSv — Manipulation ciblée

- **Scénario :** Deux LAN du site doivent recevoir des /64 distincts découpés à partir du bloc `2001:db8:1200:ab00::/56`.
- **Topologie / préparation :** R1 G0/0 relie VPCS-A et R1 G0/1 relie VPCS-B. Configurez les adresses et passerelles du tableau; activez `ipv6 unicast-routing`.
- **Commandes et étapes :** Appliquez la configuration IOS du bloc « Mise en œuvre ». Vérifiez que `ab01` et `ab02` sont dans la plage `ab00`–`abff`; ne créez pas de routes statiques, car les deux LAN sont directement connectés à R1.
- **Vérification / résultat attendu :** `show ipv6 route connected` affiche les deux /64; chaque VPCS ping sa passerelle puis VPCS-A ping `2001:db8:1200:ab02::10`. Vérifiez la limite /56 si un préfixe se chevauche.
- **Dépannage / remise à zéro :** vérifiez le câblage, les adresses, les longueurs `/64` et les passerelles. Restaurez le préfixe `ab02` sur G0/1 après la panne; `default interface GigabitEthernet0/0` et `GigabitEthernet0/1` annule la configuration de l’exercice.
