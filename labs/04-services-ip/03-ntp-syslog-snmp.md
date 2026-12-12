# Lab 03 — NTP, syslog et SNMP

## Mission

- **Difficulté :** intermédiaire · **Durée :** 60–90 min
- **Scénario :** l'agence centralise l'heure, les journaux et la supervision de R1 sur le serveur du LAN d'administration.
- **Mission :** synchroniser R1 sur un serveur NTP local, envoyer un événement au collecteur syslog et lire un objet SNMPv3 depuis le poste de supervision.
- **Matériel :** Packet Tracer ou GNS3, routeur IOS, VM Linux et poste d'administration sur le réseau isolé.

## Topologie et adressage

| Équipement | Adresse |
|---|---|
| R1 | `192.168.30.1/24` |
| Serveur Linux NTP/syslog/SNMP | `192.168.30.10/24` |
| Poste manager SNMP | `192.168.30.20/24` |

Dans Packet Tracer, le service NTP intégré du serveur peut remplacer chrony. Si l'image IOS n'implémente pas une fonction SNMP, configurez l'agent Linux ci-dessous et testez-le depuis le manager; le reste du lab demeure testable sur Linux.

## Préparation du serveur Linux

Configurer l'interface serveur en `192.168.30.10/24`. Sur une VM isolée, installer seulement les outils absents :

```sh
sudo apt-get update
sudo apt-get install -y chrony rsyslog snmpd snmp
```

### NTP avec chrony

Ajouter à `/etc/chrony/chrony.conf` :

```text
bindaddress 192.168.30.10
allow 192.168.30.0/24
local stratum 10
```

Retirer ou commenter une directive `pool`/`server` préexistante uniquement si cette VM doit rester entièrement isolée. Vérifier la configuration et redémarrer :

```sh
sudo chronyd -p -f /etc/chrony/chrony.conf
sudo systemctl restart chrony
chronyc tracking
chronyc sources -v
```

Une référence locale non synchronisée à une source amont permet le test de convergence, mais n'est pas une référence de temps précise.

### Collecteur syslog

Créer `/etc/rsyslog.d/30-lab-network.conf` :

```text
module(load="imudp")
input(type="imudp" address="192.168.30.10" port="514")
if ($fromhost-ip == "192.168.30.1") then {
    action(type="omfile" file="/var/log/lab-network.log")
    stop
}
```

Créer le fichier de log avec propriétaire rsyslog puis valider/redémarrer :

```sh
sudo install -o syslog -g adm -m 0640 /dev/null /var/log/lab-network.log
sudo rsyslogd -N1
sudo systemctl restart rsyslog
ss -lun | grep ':514'
```

Si la distribution utilise un compte différent, attribuer le fichier au compte de service rsyslog local. Le port UDP/514 doit être accessible seulement depuis R1 dans le lab.

### Agent SNMPv3 de secours (si IOS n'a pas d'agent)

Sur le serveur, limiter l'écoute au LAN de lab dans `/etc/snmp/snmpd.conf` (remplacer toute directive `agentAddress` active préexistante) :

```text
agentAddress udp:192.168.30.10:161
rouser LAB-MON priv
sysLocation Lab-CCNA
sysContact admin@example.invalid
```

Créer l'utilisateur dans `/var/lib/snmp/snmpd.conf` avec des placeholders remplacés localement par deux secrets aléatoires propres à cette VM (au moins 8 caractères dans les outils Net-SNMP) :

```text
createUser LAB-MON SHA <AUTH_SECRET_PLACEHOLDER> AES <PRIV_SECRET_PLACEHOLDER>
```

Protéger ce fichier (`sudo chmod 600 /var/lib/snmp/snmpd.conf`), redémarrer `snmpd`, puis vérifier `sudo systemctl status snmpd`. Ne réutiliser aucun secret, ne pas les mettre dans un compte rendu et ne pas ouvrir UDP/161 hors du réseau de lab.

### Services Packet Tracer

Sur le serveur Packet Tracer, dans **Desktop > IP Configuration**, saisir `192.168.30.10/24`. Dans **Services > NTP**, activer le service; dans **Services > SYSLOG**, activer l'écoute. Utiliser les événements de la boucle locale décrits plus bas et consulter l'onglet Syslog du serveur. Si la version ne fournit pas de test SNMPv3 authPriv avec manager, exécuter uniquement cette partie sur GNS3/Linux avec `snmpd` et `snmpget`.

## Manipulations

1. Démarrer les services du serveur Linux ou Packet Tracer sur `192.168.30.10`.
2. Configurer l'interface et les trois destinations de service sur R1.
3. Attendre la synchronisation, générer l'événement de test sur Loopback0 et interroger `sysDescr.0`.
4. Vérifier les critères ci-dessous; si IOS ne fournit pas l'agent SNMPv3, faire la requête sur `snmpd` Linux.

## Configuration Cisco IOS

Sur Packet Tracer/GNS3, configurez R1. Remplacer les placeholders par des secrets de lab uniquement lors de la saisie.

```text
enable
configure terminal
interface GigabitEthernet0/0
 description SERVICES-LAB
 ip address 192.168.30.1 255.255.255.0
 no shutdown
exit
service timestamps log datetime msec localtime show-timezone
ntp server 192.168.30.10
logging host 192.168.30.10
logging trap informational
logging on
snmp-server view LAB-READ iso included
ip access-list standard SNMP-MANAGER
 permit host 192.168.30.20
exit
snmp-server group LAB-V3 v3 priv read LAB-READ access SNMP-MANAGER
snmp-server user LAB-MON LAB-V3 v3 auth sha <AUTH_SECRET_PLACEHOLDER> priv aes 128 <PRIV_SECRET_PLACEHOLDER>
end
```

En Packet Tracer, activez le service NTP du serveur `192.168.30.10` si disponible. Si une version IOS n'accepte pas `sha` ou `aes 128`, employer les choix compatibles avec cette image uniquement dans le lab; si SNMPv3 agent n'est pas pris en charge, ne réduisez pas la sécurité : utiliser l'agent Linux de secours.

## Tests

1. **NTP :** attendre quelques minutes, puis sur R1 exécuter :

   ```text
   show clock
   show ntp status
   show ntp associations
   ```

2. **Syslog :** sur R1, créer un événement sans interrompre une liaison :

   ```text
   configure terminal
   interface Loopback0
    description TEST-SYSLOG-LAB
    shutdown
    no shutdown
   end
   ```

   Sur le serveur : `sudo tail -n 20 /var/log/lab-network.log`. Dans Packet Tracer, consulter le journal du serveur.

3. **SNMP :** depuis `192.168.30.20`, interroger le champ système `sysDescr.0`. Avec l'agent IOS :

   ```sh
   snmpget -v3 -l authPriv -u LAB-MON -a SHA -A '<AUTH_SECRET_PLACEHOLDER>' \
     -x AES -X '<PRIV_SECRET_PLACEHOLDER>' 192.168.30.1 1.3.6.1.2.1.1.1.0
   ```

   Pour l'agent Linux de secours, remplacer la cible par `192.168.30.10`. Les valeurs des options `-A` et `-X` ne doivent être que des secrets jetables de ce lab. Si disponibles, utiliser l'invite interactive de l'outil au lieu de passer les secrets en arguments.

## Correction et critères de réussite

Sur R1, examiner `show clock`, `show ntp status`, `show ntp associations`, `show logging`, `show snmp` et `show access-lists SNMP-MANAGER`. Sur Linux, examiner `chronyc tracking`, les dernières lignes du journal et `systemctl status` des services.

**Réussite si :**

- R1 indique une horloge synchronisée et une association NTP vers `192.168.30.10` (ou service NTP Packet Tracer);
- le changement d'état de Loopback0 apparaît dans le fichier syslog avec l'adresse source R1;
- `snmpget` retourne une valeur `sysDescr.0` sans `timeout` ni `authorizationError`;
- une requête SNMP lancée depuis une autre adresse que `192.168.30.20` ne reçoit pas de réponse lorsque l'ACL est appliquée (tester seulement avec un poste de lab).

En cas d'échec, tester d'abord le ping, l'écoute UDP/123/514/161 et l'adressage. Pour SNMP vérifier utilisateur, niveau `authPriv`, algorithmes/secrets identiques et ACL. Retirer ou restaurer toute règle de pare-feu modifiée pendant le dépannage.
