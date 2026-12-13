**Niveau de difficulté : Junior**

# Correction — Premier ping et adressage IPv4

## Configuration initiale

Les deux adresses appartiennent à `192.0.2.0/24`. Les hôtes sont dans le même
sous-réseau et communiquent directement par le switch; aucune passerelle
n'est requise.

Le premier ping peut afficher une perte initiale pendant la résolution ARP.
PC-A diffuse une requête ARP pour découvrir la MAC de PC-B, puis envoie les
requêtes ICMP Echo. Le ping inverse doit également recevoir des réponses.

## Après le changement de masque

Avec PC-B en `192.0.2.130/25`, il considère PC-A (`192.0.2.10`) comme distant,
mais aucune passerelle n’est configurée; le ping échoue. PC-A, toujours en
`/24`, considère PC-B local et envoie une requête ARP. Cette asymétrie illustre
la décision locale/distante prise à partir du masque.

Après restauration de `255.255.255.0` sur PC-B, les deux hôtes ont des
paramètres cohérents et le ping doit fonctionner à nouveau.

## Points à vérifier

- PC-A : `192.0.2.10/24`; PC-B : `192.0.2.130/24`.
- Les deux liens sont actifs et les adresses ne sont pas dupliquées.
- Aucune passerelle n'est nécessaire pour joindre un hôte du même réseau.
- Le masque détermine si une destination est considérée locale ou distante.

## Atelier pratique GNS3 — Vérifier la correction

Recréez la topologie de l’énoncé : `PC-A (VPCS) — SW1 (IOSvL2) — PC-B
(VPCS)`, sans routeur ni passerelle.

```text
PC-A> ip 192.0.2.10/24
PC-B> ip 192.0.2.130/24
PC-A> ping 192.0.2.130
PC-B> ping 192.0.2.10
```

Les pings réussissent avec le masque `/24`. Avec PC-B temporairement en
`192.0.2.130/25`, le test échoue; après restauration du
masque `/24`, les réponses reprennent. `show ip` sur VPCS et la table MAC de
SW1 confirment les paramètres et l’apprentissage des deux hôtes. Aucun
routeur ne participe à cet échange local.
