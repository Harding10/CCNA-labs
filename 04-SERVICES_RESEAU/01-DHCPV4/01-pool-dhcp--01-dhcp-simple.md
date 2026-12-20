**Niveau de difficulté : Junior**

# Lab 01 — Configurer un pool DHCP simple

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SERVICES-7C3AED?style=for-the-badge" alt="Domaine services">
</div>


## Scénario

Dans un LAN GNS3 isolé `192.0.2.0/24`, R1 fournit le service DHCP à PC-A (VPCS) ; la mission porte sur « configurer un pool dhcp simple ».

## Objectif

Configurer un routeur Cisco IOS pour donner automatiquement une adresse IPv4,
un masque, une passerelle et un serveur DNS à deux clients.

## Topologie et adressage

```text
PC-A ──┐
       ├── SW1 ── R1 G0/0
PC-B ──┘
```

Le réseau est `192.0.2.0/24`. L'interface R1 G0/0 sera `192.0.2.1`. Les clients
doivent recevoir une adresse comprise entre `.100` et `.149`. Les préfixes
sont réservés aux exemples et au laboratoire.

## Configuration de R1

Adaptez le nom de l'interface à votre équipement :

```text
enable
configure terminal
interface GigabitEthernet0/0
 description LAB-DHCP
 ip address 192.0.2.1 255.255.255.0
 no shutdown
exit
ip dhcp excluded-address 192.0.2.1 192.0.2.99
ip dhcp excluded-address 192.0.2.150 192.0.2.254
ip dhcp pool LAB-LAN
 network 192.0.2.0 255.255.255.0
 default-router 192.0.2.1
 lease 0 2
end
```

## Manipulations

1. Reliez les deux PC et R1 au même commutateur.
2. Activez DHCP dans les paramètres IP de PC-A et PC-B.
3. Renouvelez les baux ou basculez chaque client de DHCP à statique puis de
   nouveau à DHCP si nécessaire.
4. Sur R1, vérifiez l'interface, le pool et les baux :

   ```text
   show ip interface brief
   show ip dhcp pool
   show ip dhcp binding
   show ip dhcp conflict
   ```

5. Depuis chaque PC, pinguez la passerelle `192.0.2.1`.

## Résultats attendus

Les clients reçoivent chacun une adresse unique dans la plage `.100–.149`,
le masque `/24` et la passerelle `.1`. Les baux figurent dans
`show ip dhcp binding`, et les deux clients pinguent la passerelle.

## Dépannage

Si un client ne reçoit pas de bail, vérifiez d'abord le lien, l'état `up/up`
de G0/0, le VLAN d'accès, le réseau déclaré dans le pool et qu'aucun autre
serveur DHCP ne répond sur cette maquette. Une réservation DNS n'implique pas
que le serveur DNS soit présent ou joignable.

## À rendre

Conservez la configuration du pool, les adresses obtenues, les sorties des
commandes de vérification et un ping vers la passerelle.
