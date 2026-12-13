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

Avec `192.0.2.11/25`, PC-B considère appartenir à `192.0.2.0/25`. PC-A,
configuré en `192.0.2.10/24`, pense toujours que PC-B est local. Ce désaccord
sur le préfixe peut entraîner un échec ou un comportement asymétrique selon
la simulation; le test doit être documenté, sans interpréter une première
perte ARP comme une panne persistante.

Après restauration de `255.255.255.0` sur PC-B, les deux hôtes ont des
paramètres cohérents et le ping doit fonctionner à nouveau.

## Points à vérifier

- PC-A : `192.0.2.10/24`; PC-B : `192.0.2.11/24`.
- Les deux liens sont actifs et les adresses ne sont pas dupliquées.
- Aucune passerelle n'est nécessaire pour joindre un hôte du même réseau.
- Le masque détermine si une destination est considérée locale ou distante.

## Atelier pratique GNS3 — Correction — Premier ping et adressage IPv4


**Scénario :** Un poste neuf doit recevoir une adresse d’un LAN de test et joindre sa passerelle après configuration IPv4.

### Topologie et mise en place

1. Ajoutez `R1 (IOSv) — SW1 (IOSvL2) — PC-A (VPCS)`; reliez R1 `Gi0/0` et PC-A à deux ports access du même VLAN.
2. Dans VPCS, demandez `ip 192.0.2.10/24 192.0.2.1` après configuration du routeur.

### Configuration IOS / VPCS

```ios
R1# configure terminal
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.1 255.255.255.0
R1(config-if)# no shutdown
R1(config)# end
R1# show ip interface brief
```

VPCS : `ip 192.0.2.10/24 192.0.2.1`, `show ip`, `ping 192.0.2.1`. Le ping doit répondre et l’interface doit être `up/up`.

### Dépannage et remise à zéro

Vérifiez VLAN, lien, passerelle, masque et `show interfaces gi0/0`; effacez l’adresse avec `default interface gi0/0` ou restaurez le projet non sauvegardé.
