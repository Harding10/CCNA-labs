**Niveau de difficulté : Avancé**

# Lab 05 — Redondance de passerelle avec HSRP

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-ROUTING-7C3AED?style=for-the-badge" alt="Domaine routing">
</div>

## Fiche

- **Durée :** 75 à 90 minutes
- **Scénario :** deux routeurs Cisco partagent un VLAN de postes. HSRP
  présente une adresse de passerelle virtuelle et transfère le rôle actif
  au routeur de secours lorsqu’une panne est injectée.
- **Objectifs :** configurer HSRP, vérifier les états actif/standby et
  l’adresse virtuelle, tester une bascule et remettre le réseau en service.
- **Matériel requis :** Cisco Packet Tracer avec deux routeurs 2911 (image
  Packet Tracer prenant en charge `standby`) ou, en équipement/émulation,
  deux images Cisco IOSv dont la documentation de version confirme le
  support HSRP; un commutateur Cisco 2960 et un PC.
- **Important :** ce laboratoire configure réellement HSRP, il ne s’agit
  pas d’une comparaison de FHRP. Si `standby ?` n’existe pas sur
  l’interface, ne pas remplacer HSRP par deux passerelles indépendantes :
  utiliser le plan de remplacement ci-dessous.

## Topologie et adressage

Connecter R1 G0/0, R2 G0/0 et le PC à trois ports d’accès du même
commutateur. Utiliser SW1 Fa0/1 pour R1, Fa0/2 pour R2 et Fa0/3 pour le
PC. Tous ces ports appartiennent au VLAN 50; aucun trunk ni réseau WAN
n’est nécessaire pour tester la redondance de passerelle locale.

| Équipement / interface | Adresse / rôle |
|---|---|
| R1 G0/0 | 192.168.50.2/24, priorité HSRP 110 |
| R2 G0/0 | 192.168.50.3/24, priorité HSRP 100 |
| HSRP groupe 50 | VIP 192.168.50.1 |
| PC | 192.168.50.10/24, passerelle 192.168.50.1 |

## Réalisation

1. Construire le câblage et configurer SW1 comme indiqué ci-dessous.
2. Vérifier la disponibilité de HSRP avant de commencer :
   `show version`, puis `interface g0/0` et `standby ?` en mode
   configuration d’interface. L’image doit accepter `standby <groupe> ip`.
3. Configurer les deux routeurs et le PC, puis confirmer R1 actif, R2
   standby et le ping de la VIP.
4. Depuis le PC, lancer des pings répétés vers `192.168.50.1`. Arrêter
   l’interface de R1, constater la bascule et le retour des réponses.
5. Réactiver R1; avec `preempt`, il reprend le rôle actif. Vérifier les
   états puis remettre l’interface en service.

## Configuration complète

Commutateur Cisco 2960 :

```text
SW1
enable
configure terminal
vlan 50
 name CLIENTS
interface range fa0/1 - 3
 switchport mode access
 switchport access vlan 50
 no shutdown
end
```

R1 :

```text
R1
enable
configure terminal
interface g0/0
 ip address 192.168.50.2 255.255.255.0
 standby 50 ip 192.168.50.1
 standby 50 priority 110
 standby 50 preempt
 no shutdown
end
```

R2 :

```text
R2
enable
configure terminal
interface g0/0
 ip address 192.168.50.3 255.255.255.0
 standby 50 ip 192.168.50.1
 standby 50 priority 100
 standby 50 preempt
 no shutdown
end
```

Sur le PC, saisir l’adresse `192.168.50.10`, le masque
`255.255.255.0` et la passerelle `192.168.50.1`. Il n’est pas nécessaire
de configurer une route statique : ce lab vérifie la redondance du premier
saut sur le VLAN, pas une sortie vers un réseau distant.

## Vérification, panne et correction

Après convergence, exécuter :

```text
SW1# show vlan brief
SW1# show interfaces status
R1# show ip interface brief
R1# show standby brief
R1# show standby
R2# show standby brief
R1# ping 192.168.50.3
R1# ping 192.168.50.1
```

Attendu : les trois ports sont dans VLAN 50 et actifs; R1 est `Active`,
R2 est `Standby`, groupe 50 et VIP `192.168.50.1` sont identiques sur les
deux routeurs. Le PC pingue `192.168.50.1`.

Injecter une panne sur R1 :

```text
R1# configure terminal
R1(config)# interface g0/0
R1(config-if)# shutdown
R1(config-if)# end
```

R2 devient actif après expiration des Hello HSRP; un ou plusieurs paquets
peuvent être perdus pendant la convergence. La VIP doit ensuite répondre
au PC. **Correction** : remettre R1 en ligne et laisser `preempt` faire
reprendre le rôle prioritaire :

```text
R1# configure terminal
R1(config)# interface g0/0
R1(config-if)# no shutdown
R1(config-if)# end
```

Confirmer avec `show standby brief` que R1 est actif et R2 standby, puis
répéter le ping depuis le PC.

**Critères de réussite :** la VIP répond avant et après panne; l’état
nominal est R1 actif/R2 standby; pendant la panne de R1, R2 devient actif
et prend en charge la VIP; après correction, R1 reprend le rôle actif
grâce à sa priorité et à `preempt`. Noter le nombre de pings perdus et les
états observés plutôt que d’exiger une durée de bascule identique sur
toutes les images.

## Plan de remplacement si HSRP est indisponible

Le remplacement reste un essai HSRP pratique : dans Packet Tracer, supprimer
les routeurs non compatibles et déposer deux **Cisco 2911**; reconnecter
leurs G0/0 et refaire la configuration ci-dessus. Dans CML ou une autre
plateforme, choisir deux images Cisco IOSv explicitement documentées comme
compatibles HSRP. Vérifier `standby ?` avant de poursuivre. Si le support
n’est pas confirmé, arrêter le test sur cette image et basculer vers le
matériel/émulateur Cisco compatible; ne pas rendre un résultat théorique
comme s’il avait été exécuté.

## Dépannage

- `standby` refusé : vérifier le modèle, la version et le support de
  l’image; appliquer le plan de remplacement.
- Aucun état HSRP : même VLAN L2, même sous-réseau et même numéro de groupe;
  confirmer `up/up` et les ports d’accès avec `show vlan brief`.
- Deux routeurs actifs : vérifier la connectivité L2, l’adresse de groupe
  et les paramètres HSRP sur les deux équipements.
- Le PC ne joint pas la VIP : contrôler IP, masque, passerelle, VLAN du
  port PC et les états avec `show standby brief`.
- R1 ne reprend pas le rôle actif : vérifier priorité 110 et
  `standby 50 preempt`.

## Atelier pratique GNS3 — Lab 05 : Redondance de passerelle avec HSRP


**Scénario :** Deux routeurs fournissent une passerelle virtuelle HSRP à PC-A; la bascule est testée en arrêtant une interface de lab.

### Topologie et mise en place

1. Reliez `R1`, `R2` et `PC-A (VPCS)` au même switch/LAN `192.0.2.0/24`; R1=`.2`, R2=`.3`, IP virtuelle=`.1`; définissez R1 préféré.
2. Sur les deux routeurs, configurez l’adresse physique de `Gi0/0`, activez-la et appliquez :

### Configuration IOS / VPCS

```ios
R1(config)# interface gi0/0
R1(config-if)# ip address 192.0.2.2 255.255.255.0
R1(config-if)# standby 10 ip 192.0.2.1
R1(config-if)# standby 10 priority 120
R1(config-if)# standby 10 preempt
R1(config-if)# no shutdown
R2(config)# interface gi0/0
R2(config-if)# ip address 192.0.2.3 255.255.255.0
R2(config-if)# standby 10 ip 192.0.2.1
R2(config-if)# standby 10 preempt
R2(config-if)# no shutdown
```

`show standby brief` doit indiquer R1 Active et R2 Standby; VPCS `ip 192.0.2.10/24 192.0.2.1`, `ping 192.0.2.1`. Le ping doit continuer ou reprendre vers l’IP virtuelle après bascule.

### Dépannage et remise à zéro

Dépannage : vérifiez VLAN, groupe, IP virtuelle et état de chaque interface. Testez `shutdown` sur R1 puis rétablissez avec `no shutdown`; supprimez `standby 10 ...` ou restaurez le projet.
