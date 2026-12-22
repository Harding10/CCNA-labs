# Lab 03 — Syslog centralisé

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-LAB-059669?style=for-the-badge" alt="Type lab">
  <img src="https://img.shields.io/badge/DOMAINE-SYSLOG-NTP-7C3AED?style=for-the-badge" alt="Domaine syslog-ntp">
</div>

**Niveau : Intermédiaire**

## Objectif

Envoyer les journaux de R1 à un serveur central (ta machine) pour les conserver et les consulter au même endroit, avec la bonne heure grâce à NTP.

## Scénario professionnel

Vous êtes technicien réseau dans une PME qui ne souhaite plus consulter les journaux localement sur chaque équipement. Votre responsable vous demande de centraliser les événements du routeur R1 vers le serveur Linux `rsyslog` (`192.168.122.1`) accessible via le réseau de gestion.

Votre mission consiste à :

1. Configurer R1 pour horodater et transmettre ses journaux vers `192.168.122.1` en précisant l'interface source.
2. Préparer le service `rsyslog` en écoute UDP 514 avec un filtre dédié aux messages de R1.
3. Générer des événements sur R1 et confirmer leur réception en temps réel dans `/var/log/lab-reseau.log`.
4. Tester l'impact du niveau `logging trap` sur les messages effectivement transmis au serveur.

## Topologie

```text
R1 (f0/0) ──── Nœud NAT de GNS3 ──── ta machine (serveur syslog)
```

| Équipement | Adresse |
|---|---|
| R1 f0/0 | Attribuée par DHCP en `192.168.122.x/24` (à relever) |
| Ta machine | `192.168.122.1` |

## Prérequis

[Lab 01](lab-01-junior-syslog-local.md) et [lab 02](lab-02-intermediaire-ntp.md). `rsyslog` installé sur ta machine (présent par défaut sur la plupart des distributions Linux).

## Configuration

### R1

```text
enable
configure terminal
hostname R1
service timestamps log datetime msec localtime show-timezone
interface FastEthernet0/0
 ip address dhcp
 no shutdown
exit
interface Loopback1
 ip address 10.10.10.1 255.255.255.255
exit
logging source-interface FastEthernet0/0
logging host 192.168.122.1
logging trap informational
end
write memory
```

Relève l'adresse de `f0/0` : `show ip interface brief` (notée `<IP-R1>`).

### Ta machine : le serveur rsyslog

Crée le fichier `/etc/rsyslog.d/10-lab-reseau.conf` :

```text
module(load="imudp")
input(type="imudp" port="514")

if $fromhost-ip == '<IP-R1>' then /var/log/lab-reseau.log
& stop
```

Remplace `<IP-R1>` par l'adresse relevée. Prépare le fichier et relance le service :

```text
sudo touch /var/log/lab-reseau.log
sudo chmod 640 /var/log/lab-reseau.log
sudo systemctl restart rsyslog
```

Suis le journal en direct : `sudo tail -f /var/log/lab-reseau.log`.

## Vérification

1. Sur R1 : `ping 192.168.122.1` répond.
2. Sur R1 : `show logging`. En tête : `Trap logging: level informational` et `Logging to 192.168.122.1 ... (udp port 514 ...)`.
3. Sur R1 : `interface Loopback1`, `shutdown`, `no shutdown`.
4. Dans `tail -f` sur ta machine, les messages arrivent : `%LINK-5-CHANGED` et `%LINEPROTO-5-UPDOWN`, avec l'horodatage de R1.
5. Passe le niveau à `warnings` : `logging trap warnings` sur R1. Refais `shutdown` / `no shutdown` : **rien** n'arrive sur ta machine (niveau 5, plus bas que `warnings`). Remets `logging trap informational`.
6. Génère un autre type de message : `configure terminal` puis `end` : le message `%SYS-5-CONFIG_I: Configured from console` arrive aussi.

## À retenir

- `logging host` + `logging trap <niveau>` = les messages jusqu'à ce niveau partent vers le serveur.
- La date des messages vient de R1 : sans NTP, les journaux de plusieurs équipements ne peuvent pas être ordonnés.
- Syslog utilise UDP 514 : sans accusé de réception. Un message peut se perdre.

## Si ça ne marche pas

| Symptôme | À vérifier |
|---|---|
| Rien ne s'affiche sur ta machine | `sudo ss -ulnp | grep 514` : `rsyslog` écoute-t-il ? Un pare-feu local bloque-t-il UDP 514 ? L'adresse du filtre est-elle celle de R1 ? |
| `ping 192.168.122.1` échoue | Le nœud NAT est-il démarré et `f0/0` a-t-elle une adresse (DHCP) ? |
| Les messages arrivent dans `/var/log/syslog` au lieu du fichier | Le filtre `$fromhost-ip` ne correspond pas : vérifie l'adresse. |
