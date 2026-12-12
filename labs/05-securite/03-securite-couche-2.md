# Lab 03 — Sécurité de couche 2

## Fiche du lab

- **Niveau :** Avancé
- **Durée :** 90 à 120 minutes
- **Scénario :** dans un commutateur de maquette, un port utilisateur du VLAN 10 ne doit apprendre qu’une adresse MAC. Les ports clients ne sont pas autorisés à fournir des baux DHCP ni à annoncer des correspondances ARP non vérifiées. Seul le lien vers l’infrastructure de confiance peut recevoir des messages DHCP serveur et des ARP validés.
- **Objectifs :** configurer port security, PortFast/BPDU Guard, DHCP snooping et Dynamic ARP Inspection (DAI) dans le bon ordre ; distinguer port de confiance et port client ; tester les cas positifs/négatifs et savoir restaurer un port.
- **Matériel et prérequis :** commutateur Cisco IOS compatible, un lien isolé vers un serveur DHCP/routeur et deux hôtes de test ; notions de VLAN/trunk/access, DHCP, ARP et STP. Vérifier la prise en charge des fonctions par le modèle et l’image IOS.

> **Précaution :** n’exécuter que dans une maquette déconnectée de la production. Une erreur de port trust, de VLAN ou de BPDU Guard peut interrompre le service. Identifier physiquement les ports et garder un accès console.

## Topologie

```text
Hôte A ── Gi0/2 [SW1] Gi0/1 ── routeur/serveur DHCP (lien de confiance)
Hôte B ── Gi0/3       VLAN 10 : 192.0.2.0/24
```

Gi0/1 transporte le VLAN 10 vers le routeur/serveur DHCP ; Gi0/2 et Gi0/3 sont des ports d’accès utilisateurs. Seul Gi0/1 est trusted pour DHCP snooping et DAI. Si le serveur DHCP est un autre port du commutateur, adapter soigneusement la frontière de confiance.

## Étapes détaillées

1. Relever le câblage, les VLAN, l’état STP et les configurations existantes (`show vlan brief`, `show interfaces status`, `show spanning-tree`). Confirmer qu’aucun lien de production n’est connecté.
2. Créer/valider le VLAN 10 et les ports d’accès. Sur Gi0/2, activer port security avec maximum 1, apprentissage sticky et violation `restrict` : les trames de la MAC non autorisée sont rejetées, mais le port ne passe pas en err-disabled.
3. Activer PortFast et BPDU Guard sur le port terminal uniquement. Ne jamais activer PortFast sur un lien inter-commutateurs.
4. Activer DHCP snooping globalement puis pour le VLAN 10. Configurer Gi0/1 comme trusted ; conserver les ports hôtes untrusted et appliquer une limite de débit raisonnable (ici 15 messages DHCP/s, à ajuster aux capacités et au scénario).
5. **Après DHCP snooping**, activer DAI pour le VLAN 10. Les ports d’accès restent untrusted ; le lien vers le routeur/DHCP est trusted. Les hôtes doivent d’abord obtenir un bail pour alimenter la table de bindings.
6. Vérifier les bindings. Tester un renouvellement DHCP normal ; brancher ensuite un DHCP serveur de test uniquement sur un port client pour constater le blocage. Tester une incohérence ARP uniquement avec des paquets générés par l’outil de simulation ou un équipement de test contrôlé.
7. Pour port security, apprendre la MAC de Hôte A, puis remplacer l’hôte par Hôte B sur Gi0/2. Vérifier l’incrément du compteur de violation sans provoquer une panne globale. Ne pas envoyer de BPDU vers le réseau : le test BPDU Guard se fait dans un environnement isolé et provoque normalement l’err-disable du port.
8. Documenter les résultats, puis retirer les protections expérimentales ou restaurer le switch à la configuration sauvegardée.

## Correction complète — exemple IOS

Les syntaxes de limite, de logging et d’affichage peuvent varier selon IOS/IOS XE. Gi0/1 doit réellement mener à l’équipement de confiance décrit dans la topologie.

```text
configure terminal
vlan 10
 name CLIENTS-LAB
!
ip dhcp snooping
ip dhcp snooping vlan 10
!
interface GigabitEthernet0/1
 description UPLINK_VERS_ROUTEUR_DHCP_LAB
 switchport mode access
 switchport access vlan 10
 ip dhcp snooping trust
!
interface GigabitEthernet0/2
 description CLIENT_AUTORISE_LAB
 switchport mode access
 switchport access vlan 10
 switchport port-security
 switchport port-security maximum 1
 switchport port-security mac-address sticky
 switchport port-security violation restrict
 spanning-tree portfast
 spanning-tree bpduguard enable
 ip dhcp snooping limit rate 15
!
interface GigabitEthernet0/3
 description CLIENT_TEST_LAB
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 spanning-tree bpduguard enable
 ip dhcp snooping limit rate 15
end
```

Appliquer d’abord cette phase, connecter/renouveler les clients DHCP puis vérifier que leurs baux sont présents dans `show ip dhcp snooping binding`. **Seulement après**, activer DAI :

```text
configure terminal
interface GigabitEthernet0/1
 ip arp inspection trust
!
ip arp inspection vlan 10
end
```

Le trusted DAI doit être limité au chemin vers la passerelle/serveur de confiance. DAI s’appuie typiquement sur la base de bindings DHCP snooping. Un équipement à IP statique risque donc d’être rejeté tant qu’une entrée de validation appropriée (par exemple une ARP ACL, selon l’image et le besoin) n’est pas définie. Ne pas rendre les ports clients trusted pour contourner ce problème.

### Contrôles et résultats attendus

```text
show port-security interface GigabitEthernet0/2
show port-security address
show spanning-tree interface GigabitEthernet0/2 detail
show ip dhcp snooping
show ip dhcp snooping binding
show ip arp inspection vlan 10
show ip arp inspection interfaces
show interfaces status
```

- Hôte A reçoit un bail DHCP sur le VLAN 10 et sa MAC est apprise sticky.
- Une seconde MAC sur Gi0/2 entraîne une violation `restrict` et une hausse du compteur ; le port reste généralement up et la trame non autorisée est rejetée.
- Les offres DHCP serveur reçues depuis un port untrusted sont rejetées ; le serveur légitime situé derrière Gi0/1 reste accessible.
- DAI valide les ARP correspondant aux bindings et rejette les incohérences ; vérifier les compteurs/logs DAI.
- Une BPDU inattendue sur un port équipé de BPDU Guard place typiquement ce port en err-disabled. C’est attendu mais disruptif.

## Analyse positive / négative et remise en état

| Protection | Cas permis | Cas rejeté / événement attendu |
|---|---|---|
| Port security (maximum 1) | MAC apprise de l’hôte prévu | Autre MAC : violation, trame bloquée avec `restrict` |
| BPDU Guard | Hôte terminal sans BPDU | BPDU reçue sur le port edge : port err-disabled |
| DHCP snooping | Réponse du serveur sur Gi0/1 trusted | Offre serveur sur un port client untrusted : rejet |
| DAI | ARP cohérent avec le binding DHCP | ARP non validé sur port untrusted : rejet |

Pour effacer une MAC sticky et réapprendre l’hôte, vérifier la syntaxe de l’image ; généralement, retirer l’entrée apprise de la configuration puis faire `shutdown` / `no shutdown` du port. Un port err-disabled après BPDU Guard ne doit être réactivé qu’après retrait de la cause ; puis `shutdown` et `no shutdown` peuvent le réinitialiser. Ne désactiver ni DHCP snooping ni DAI globalement pour masquer un défaut de câblage ou de bindings.

**Retour arrière complet :** depuis la console, restaurer le snapshot de départ ou retirer uniquement les lignes ajoutées pendant ce TP. Sur Gi0/2 et Gi0/3, retirer `switchport port-security`, `spanning-tree portfast`, `spanning-tree bpduguard enable` et `ip dhcp snooping limit rate`. Sur Gi0/1, retirer `ip dhcp snooping trust` et `ip arp inspection trust`. Retirer `ip arp inspection vlan 10`, puis `ip dhcp snooping vlan 10` et `ip dhcp snooping` **seulement si** ces mécanismes n’étaient pas déjà configurés. Rétablir les VLAN/ports et supprimer les MAC sticky de lab selon la sauvegarde initiale. Un port désactivé par BPDU Guard peut nécessiter `shutdown` puis `no shutdown` après correction de la cause.
