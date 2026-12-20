**Niveau de difficulté : Junior**

# Lab 01 — Créer et tester un enregistrement DNS local

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans une maquette Cisco Packet Tracer isolée, Server0 fournit DNS aux clients PC-A et PC-B raccordés à SW1. La mission porte sur « créer et tester un enregistrement dns local sans contacter de DNS externe ».

## Objectif et topologie

Configurer un serveur DNS local dans Packet Tracer, puis comparer l'accès par
adresse IP et par nom.

```text
PC-A ──┐
       ├── SW1 ── Server0 (DNS)
PC-B ──┘
```

| Équipement | Adresse IPv4 | Masque |
|---|---|---|
| Server0 | `192.0.2.53` | `255.255.255.0` |
| PC-A | `192.0.2.10` | `255.255.255.0` |
| PC-B | `192.0.2.11` | `255.255.255.0` |

Ces adresses sont réservées à la documentation et au laboratoire. Les trois
équipements sont dans le même LAN; aucune passerelle n'est nécessaire.

## Étapes

1. Configurez les adresses statiques dans **Desktop > IP Configuration**.
2. Sur Server0, ouvrez **Services > DNS**, activez le service et ajoutez
   l'enregistrement `intranet.lab.test` de type `A`, avec l'adresse
   `192.0.2.53`.
3. Sur PC-A, configurez le serveur DNS `192.0.2.53`.
4. Vérifiez d'abord `ping 192.0.2.53`, puis utilisez
   `nslookup intranet.lab.test` si la version de Packet Tracer le prend en charge.
   Vous pouvez également ouvrir `http://intranet.lab.test` si le service HTTP
   est activé sur Server0.
5. Comparez avec l'accès par adresse IP. Le ping seul ne prouve pas que DNS
   fonctionne.

## Résultats attendus

Le nom `intranet.lab.test` est résolu vers `192.0.2.53`. L'accès par IP doit
fonctionner même si le DNS est mal configuré; l'accès par nom dépend du service
DNS et de l'adresse du serveur configurée sur le client.

## Dépannage et remise

Vérifiez dans cet ordre : lien et adresses, ping de l'adresse du serveur,
service DNS activé, nom et adresse de l'enregistrement A, puis DNS configuré
sur le client. Remettez la table DNS et les résultats des tests par IP et par
nom.

## Complément pratique Cisco IOSv / GNS3 — enregistrement A local

1. Créez dans GNS3 un IOSv R1 directement relié à un VPCS PC-A. Réservez G0/0 à `192.0.2.1/24` et Loopback0 à `192.0.2.53/32`; gardez le projet isolé.
2. Sur R1, configurez l'interface, le service DNS local et une entrée A :
   ```ios
   configure terminal
   interface g0/0
    ip address 192.0.2.1 255.255.255.0
    no shutdown
   interface loopback0
    ip address 192.0.2.53 255.255.255.255
   ip domain lookup
   ip dns server
   ip host intranet.lab.test 192.0.2.53
   end
   ```
3. Sur VPCS : `ip 192.0.2.10/24 192.0.2.1`, puis `ip dns 192.0.2.1`.
4. Lancez `show hosts` sur R1 et `ping intranet.lab.test` sur PC-A.

**Attendu :** l'entrée `intranet.lab.test` pointe vers `192.0.2.53`, et le ping reçoit des réponses. IOSv ne fournit pas nécessairement `ip dns server`; vérifiez l'aide `ip dns ?` avant la configuration. Si la fonction est absente, l'image peut tester `ip host` localement mais ne peut pas servir le VPCS.

**Dépannage / remise :** vérifiez `show ip interface brief`, `show hosts`, l'IP/DNS avec `show ip` sur VPCS, et l'état de G0/0. Corrigez la cible fautive avant de retester. Utilisez un snapshot ou redémarrez R1 sans sauvegarder pour annuler les essais.
