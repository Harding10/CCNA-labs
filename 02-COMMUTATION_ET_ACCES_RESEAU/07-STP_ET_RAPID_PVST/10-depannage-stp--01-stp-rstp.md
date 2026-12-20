**Niveau de difficulté : Intermédiaire**

# TP 03 — STP/RSTP : boucle redondante et bascule

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

- **Niveau / durée :** intermédiaire, 75 min
- **Outils :** Packet Tracer ou GNS3, trois commutateurs IOS L2
- **But :** observer un port redondant bloqué, choisir la racine et vérifier la
  bascule lors d’une coupure de lien.

## Topologie et adressage

```text
S1 Gi0/1 ---------------- Gi0/1 S2
S1 Gi0/2 ---------------- Gi0/1 S3
S2 Gi0/2 ---------------- Gi0/2 S3

PC-A -- S1 Fa0/10    PC-B -- S2 Fa0/10    PC-C -- S3 Fa0/10
```

Cette liste forme le triangle redondant. Remplacez les ports si le modèle les
nomme autrement et adaptez les interfaces dans les commandes ci-dessous.

| Hôte | Port | VLAN | Adresse / masque |
|---|---|---:|---|
| PC-A | S1 Fa0/10 | 10 | 192.0.2.11/24 |
| PC-B | S2 Fa0/10 | 10 | 192.0.2.12/24 |
| PC-C | S3 Fa0/10 | 10 | 192.0.2.13/24 |

Configurez les hôtes statiquement, sans passerelle. Tous les ports du triangle
sont des trunks transportant VLAN 10.

## Configuration

Sur chaque switch, créez le VLAN et configurez les deux interfaces du triangle
(adaptez le `range` si les liens ne sont pas sur les ports indiqués) :

```text
enable
configure terminal
vlan 10
 name LAB-STP
interface range gigabitEthernet 0/1 - 2
 switchport mode trunk
 switchport trunk allowed vlan 10
 no shutdown
interface fastEthernet 0/10
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
 spanning-tree bpduguard enable
 no shutdown
end
```

N’activez PortFast/BPDU Guard que sur le port d’hôte, jamais sur les liens
inter-switch. Pour tester RSTP, configurez le même mode sur les trois switches :

```text
configure terminal
spanning-tree mode rapid-pvst
end
```

Sur S1, forcez la racine primaire; sur S2, la racine secondaire :

```text
configure terminal
spanning-tree vlan 10 root primary
end
```

```text
configure terminal
spanning-tree vlan 10 root secondary
end
```

`rapid-pvst` et les commandes `root primary/secondary` existent sur les IOS
utilisés dans ce TP; si une image GNS3 ne les propose pas, utilisez son mode
PVST/RSTP disponible et configurez des priorités numériques compatibles
(multiples de 4096).

## Tests et panne contrôlée

1. Attendez la convergence. Sur chaque switch, relevez :

   ```text
   show spanning-tree vlan 10
   show spanning-tree summary
   show interfaces trunk
   ```

   Attendu : S1 est root; un chemin redondant du triangle ne transfère pas.
   Relevez les rôles/états effectivement affichés (alternate/discarding selon
   le mode IOS).
2. Depuis PC-A, pinguez PC-B et PC-C. Les trois hôtes doivent être joignables
   malgré le port bloqué.
3. **Injecter la panne :** arrêtez le lien S1–S2 d’un côté seulement, par
   exemple sur S1 :

   ```text
   configure terminal
   interface gigabitEthernet 0/1
    shutdown
   end
   ```

   Relancez PC-A→PC-B et consultez `show spanning-tree vlan 10` sur S2/S3.
   Le lien redondant doit être utilisé après convergence.
4. **Corriger :** `no shutdown` sur S1 `Gi0/1`, attendez le retour à l’état
   stable et confirmez que S1 reste racine et que tous les pings répondent.

## Validation à conserver

- [ ] S1 root; un port redondant est bloqué avant la panne.
- [ ] Les trois hôtes communiquent avant, pendant (après convergence) et après.
- [ ] Sorties STP avant/après et lien arrêté puis rétabli consignés.

## Atelier pratique GNS3 — TP 03 : STP/RSTP : boucle redondante et bascule


**Scénario :** Deux switches IOSvL2 forment un domaine de commutation; observez le rôle/état STP puis appliquez le contrôle de cette leçon uniquement au lien de lab.

### Topologie et mise en place

1. Ajoutez `S1 — S2` (lien `Gi0/0`), créez VLAN 10 sur les deux; connectez PC-A à S1 et PC-B à S2. Utilisez `show spanning-tree vlan 10` avant changement.
2. Configurez le mécanisme de cette leçon sur l’interface de liaison; exemples IOSvL2 :

### Configuration IOS / VPCS

```ios
S1(config)# spanning-tree mode rapid-pvst
S1(config)# interface gi0/0
S1(config-if)# no shutdown
S1(config)# end
```
```ios
S1# end
```

`show spanning-tree vlan 10` expose root, rôle, coût et état de port; PC-A/PC-B doivent se joindre après convergence.

### Dépannage et remise à zéro

Dépannage : vérifiez mêmes VLANs, liens et mode STP. Pour une boucle d’essai, gardez la maquette isolée et ne créez pas de boucle de couche 2 hors GNS3; restaurez le projet.
