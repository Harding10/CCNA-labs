**Niveau de difficulté : Intermédiaire**

# TP 07 — Console et gestion SSH d’un switch

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SECURITY-7C3AED?style=for-the-badge" alt="Domaine security">
</div>


## Scénario

Dans un projet GNS3 isolé, R1 et PC-A (VPCS) forment un réseau d'administration de documentation (`192.0.2.0/24`) ; la mission porte sur « tp 07 — console et gestion ssh d’un switch avec des identifiants jetables réservés au lab ».

> **Périmètre sûr :** gardez les liens de cette maquette dans GNS3 (aucun nœud Cloud/NAT vers un réseau réel) ; utilisez uniquement les VPCS et les adresses de documentation indiqués ici.

- **Niveau / durée :** intermédiaire, 60 min
- **Outils :** Packet Tracer (2960) ou GNS3 (IOSvL2), poste d’administration
- **But :** configurer le switch par console, puis l’administrer en SSH dans un
  VLAN de gestion; reprendre la main par console après une panne in-band.

## Topologie et adressage

```text
PC-ADMIN Ethernet Fa0 -- S1 Fa0/10
PC-ADMIN RS-232 console -- S1 Console
```

| Équipement | VLAN | Adresse / masque | Passerelle |
|---|---:|---|---|
| S1, interface VLAN 99 | 99 MGMT | 192.0.2.2/24 | aucune |
| PC-ADMIN | 99 MGMT | 192.0.2.10/24 | aucune |

Pas de routeur dans le TP; la gestion est locale au même sous-réseau. Dans
Packet Tracer, reliez RS-232 du PC au port Console du switch avec le câble
console, puis ouvrez **Desktop > Terminal** (9600 baud, 8 bits, aucune parité,
1 stop bit, sans contrôle de flux).

## Configuration par console

Saisissez les commandes dans le terminal console. L’exemple de mot de passe
est réservé au simulateur : changez-le pour un autre secret temporaire et ne
réutilisez jamais un mot de passe réel.

```text
enable
configure terminal
hostname S1
ip domain-name ccna.lab
username admin privilege 15 secret CcnaLab-2026!
vlan 99
 name MGMT
interface vlan 99
 ip address 192.0.2.2 255.255.255.0
 no shutdown
interface fastEthernet 0/10
 switchport mode access
 switchport access vlan 99
 no shutdown
line console 0
 logging synchronous
 exec-timeout 10 0
exit
crypto key generate rsa modulus 1024
ip ssh version 2
line vty 0 15
 login local
 transport input ssh
end
```

Si l’image demande la taille RSA en mode interactif, exécutez `crypto key
generate rsa` puis entrez `1024`; utilisez 2048 si le modèle le supporte.
Certaines images de simulation ne proposent pas SSH/RSA. Ne remplacez pas SSH
par Telnet; dans ce cas, réalisez les tests console et consignez la limite.
Si `line vty 0 15` est refusé, utilisez `line vty ?` pour saisir la plage
disponible.

Configurez PC-ADMIN en statique : IP `192.0.2.10`, masque `255.255.255.0`,
sans passerelle.

## Tests, coupure in-band et correction

Sur S1, vérifiez :

```text
show ip interface brief
show vlan brief
show ip ssh
show running-config
```

`Vlan99` doit être `up/up` lorsque VLAN 99 est actif et que `Fa0/10` est
opérationnel. Depuis le PC, dans **Desktop > Command Prompt** :

```text
ping 192.0.2.2
ssh -l admin 192.0.2.2
```

Acceptez l’empreinte si demandé et saisissez le secret configuré. Le ping et
la connexion SSH doivent réussir; les lignes VTY n’acceptent que SSH.

**Injecter la panne :** via SSH ou console, arrêtez `Fa0/10` :

```text
configure terminal
interface fastEthernet 0/10
 shutdown
end
```

La session SSH et le ping doivent être perdus car leur chemin Ethernet est
coupé. Utilisez le câble console (le terminal console reste disponible) et
rétablissez le port :

```text
enable
configure terminal
interface fastEthernet 0/10
 no shutdown
end
```

Vérifiez `Vlan99` `up/up`, puis répétez le ping et la connexion SSH depuis
PC-ADMIN. Un port console donne un accès local de récupération; une interface
VLAN de gestion emprunte toujours le réseau Ethernet.

## Validation à conserver

- [ ] Configuration initiale effectuée par console.
- [ ] Ping et SSH réussis; seule SSH est permise sur les VTY.
- [ ] Perte in-band provoquée, port rétabli par console, SSH restauré.
- [ ] Aucune clé/identifiant réel inclus dans les preuves.

## Dépannage et remise à zéro

Vérifiez `show ip ssh`, `show crypto key mypubkey rsa`, `show users` et `show running-config | section line vty`. Testez uniquement depuis le VPCS d'administration isolé; gardez la console ouverte et confirmez que les VTY n'acceptent pas Telnet si le lab vise SSH seul. En cas de verrouillage, rétablissez l'accès par console ou restaurez le snapshot.
