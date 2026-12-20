**Niveau de difficulté : Intermédiaire**

# Correction — Routage IPv6 statique siège-agence

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-IPV6-7C3AED?style=for-the-badge" alt="Domaine ipv6">
</div>

## Fiche

- **Durée :** 45 à 75 minutes
- **Scénario :** Le réseau siège-agence de l’énoncé est validé par les routes et pings observés dans GNS3.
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

## Mise en œuvre

```text
R1
configure terminal
ipv6 unicast-routing
interface GigabitEthernet0/0
 ipv6 address 2001:db8:10:1::1/64
 no shutdown
interface GigabitEthernet0/1
 ipv6 address 2001:db8:12::1/64
 no shutdown
ipv6 route 2001:db8:20::/64 2001:db8:12::2
end

R2
configure terminal
ipv6 unicast-routing
interface GigabitEthernet0/0
 ipv6 address 2001:db8:12::2/64
 no shutdown
interface GigabitEthernet0/1
 ipv6 address 2001:db8:20::1/64
 no shutdown
ipv6 route 2001:db8:10:1::/64 2001:db8:12::1
end
```
Configurez PC-A `2001:db8:10:1::10/64` avec passerelle
`2001:db8:10:1::1`, et PC-B `2001:db8:20::10/64` avec passerelle
`2001:db8:20::1`.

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

Recréez `PC-A — SW1 — R1 — R2 — SW2 — PC-B` avec les adresses, routes et
passerelles de cette correction et de l’énoncé. Les commandes IPv6 VPCS peuvent
varier selon la version; utilisez leur aide intégrée, sans remplacer le test par
IPv4. Vérifiez les routes et les pings dans les deux sens. Retirez puis
restaurez la route statique de R1 vers `2001:db8:20::/64`; le résultat doit
correspondre à celui demandé dans l’énoncé.
