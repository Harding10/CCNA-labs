**Niveau de difficulté : Intermédiaire**

# Énoncé — Routage IPv6 statique siège-agence

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

## Fiche

- **Durée :** 45 à 75 minutes
- **Scénario :** Le siège et l’agence doivent communiquer en IPv6 avec adresses, routage aller-retour et preuves de vérification.
- **Objectifs :**
  - appliquer le concept IPv6 concerné sur Cisco ou un équivalent local;
  - vérifier les interfaces, les tables et la connectivité par des commandes exactes;
  - identifier le résultat attendu et isoler une panne contrôlée;
- **Prérequis / matériel :** GNS3 avec IOSv et VPCS; IOSvL2 uniquement pour les exercices de commutation qui en ont besoin. Vérifiez les commandes réellement prises en charge par l’image.

> Tous les adresses utilisent `2001:db8::/32`, un bloc réservé aux exemples et laboratoires. Elles ne doivent pas être annoncées ou utilisées comme adressage Internet réel.

## Topologie et adressage (schéma de référence)

```text
PC-A ─ SW1 ─ R1 ───────── R2 ─ SW2 ─ PC-B
LAN-A       link          LAN-B
2001:db8:10:1::10/64     2001:db8:20::10/64
```

| Équipement / interface | Adresse IPv6 |
|---|---|
| R1 G0/0 — LAN-A | `2001:db8:10:1::1/64` |
| R1 G0/1 — transit | `2001:db8:12::1/64` |
| R2 G0/0 — transit | `2001:db8:12::2/64` |
| R2 G0/1 — LAN-B | `2001:db8:20::1/64` |
| PC-A | `2001:db8:10:1::10/64` |
| PC-B | `2001:db8:20::10/64` |

Les adresses link-local `FE80::/10` peuvent être présentes automatiquement. Elles restent locales au lien et ne remplacent pas les adresses globales de documentation ci-dessus.

## Manipulations exactes

1. Câblez les équipements : R1 G0/0 vers SW1/PC-A, R1 G0/1 vers R2 G0/0, puis R2 G0/1 vers SW2/PC-B.
2. Configurez les adresses du tableau avec `no shutdown` et activez `ipv6 unicast-routing` sur les routeurs.
3. Configurez les passerelles des PC comme indiqué, puis réalisez les tests locaux avant les tests distants.
4. Appliquez la manipulation propre au sujet, vérifiez les sorties, puis créez et corrigez une panne précise.
5. Relevez les preuves avant et après restauration.

## Configuration attendue

Utilisez exclusivement les préfixes du tableau. Activez `ipv6 unicast-routing`
sur R1 et R2, puis ajoutez une route statique vers le LAN distant sur chaque
routeur :

```text
R1(config)# ipv6 unicast-routing
R1(config)# interface g0/0
R1(config-if)# ipv6 address 2001:db8:10:1::1/64
R1(config-if)# no shutdown
R1(config)# interface g0/1
R1(config-if)# ipv6 address 2001:db8:12::1/64
R1(config-if)# no shutdown
R1(config)# ipv6 route 2001:db8:20::/64 2001:db8:12::2

R2(config)# ipv6 unicast-routing
R2(config)# interface g0/0
R2(config-if)# ipv6 address 2001:db8:12::2/64
R2(config-if)# no shutdown
R2(config)# interface g0/1
R2(config-if)# ipv6 address 2001:db8:20::1/64
R2(config-if)# no shutdown
R2(config)# ipv6 route 2001:db8:10:1::/64 2001:db8:12::1
```

Configurez PC-A en `2001:db8:10:1::10/64` avec passerelle
`2001:db8:10:1::1`, et PC-B en `2001:db8:20::10/64` avec passerelle
`2001:db8:20::1`. Utilisez les commandes de configuration IPv6 propres au
client/simulateur.

## Vérification et résultats attendus

```text
show ipv6 interface brief
show ipv6 route
show ipv6 neighbors
ping 2001:db8:10:1::1
ping 2001:db8:20::10
```

Résultats attendus : les interfaces sont `up/up`, les préfixes directement connectés apparaissent en `C`/`L`, les voisins répondent à ICMPv6 et les PC atteignent leur passerelle puis le LAN distant lorsque le routage est configuré. Toute ligne `down`, adresse absente ou route `S`/`O`/`OE2` inattendue doit être corrigée avant le test de bout en bout.

## Panne contrôlée

Retirez temporairement un élément lié au sujet — adresse secondaire, route, activation du routage ou interface — puis vérifiez la différence. Remettez exactement la commande initiale et confirmez que la connectivité revient. Si l’émulateur ne prend pas en charge une commande ou un mécanisme indiqué, notez précisément l’absence de prise en charge au lieu de substituer silencieusement IPv4.

## À rendre

- plan d’adressage complété;
- liste des commandes exécutées;
- captures ou copies de `show ipv6 interface brief`, `show ipv6 route` et `show ipv6 neighbors`;
- résultats avant panne, pendant la panne et après restauration;
- brève explication du problème observé et justification du mécanisme IPv6 utilisé.

## Atelier pratique GNS3 IOSv — Reproduire le même scénario

Dans GNS3, câblez `PC-A — SW1 — R1 — R2 — SW2 — PC-B`. Reprenez sans
modification les adresses et routes statiques du tableau et de la configuration
attendue ci-dessus. Activez IPv6 sur les interfaces IOSv et configurez les deux
VPCS avec les adresses et passerelles indiquées. Les commandes de configuration
IPv6 des VPCS peuvent varier selon leur version; vérifiez leur aide intégrée.
Ne remplacez pas IPv6 par IPv4.

Vérifiez `show ipv6 interface brief`, `show ipv6 route`, `show ipv6 neighbors`,
les pings PC-A→PC-B et PC-B→PC-A. Pour la panne contrôlée, retirez puis
restaurez uniquement la route statique R1→LAN-B. Le ping distant doit échouer
pendant la panne et reprendre après restauration; les réseaux locaux doivent
rester joignables.
