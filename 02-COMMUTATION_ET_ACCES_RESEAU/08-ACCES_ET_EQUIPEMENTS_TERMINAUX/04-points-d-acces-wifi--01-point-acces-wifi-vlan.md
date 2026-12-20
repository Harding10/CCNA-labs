**Niveau de difficulté : Intermédiaire**

# Raccorder le port filaire d’un point d’accès à un VLAN de lab

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-SWITCHING-7C3AED?style=for-the-badge" alt="Domaine switching">
</div>

## Scénario et objectif

Un AP autonome à SSID unique doit être raccordé à un VLAN de laboratoire.
Configurez le port filaire de gestion comme port access, puis vérifiez
l’apprentissage L2. La maquette ne doit pas être raccordée à un AP réel.

## Rappel minimal

Pour un AP à SSID unique, le lien vers le switch peut être un port access
du VLAN correspondant. Plusieurs SSID/VLAN nécessitent une prise en charge
du trunk par l’AP et le switch; ne la présumez pas.

## Matériel, topologie et adressage

GNS3 ou Packet Tracer, switch Cisco simulé, deux VPCS. Topologie
`PC-MGMT — SW1 Gi0/0` et `PC-CLIENT — SW1 Gi0/1`; VLAN 50. Adresse de
gestion représentée par PC-MGMT `192.0.2.10/24`, client simulé
`192.0.2.20/24`. Aucun signal radio n’est nécessaire.

Dans Packet Tracer, utilisez deux PC et configurez-les via **Desktop > IP
Configuration**; les commandes VPCS sont réservées à GNS3.

## Étapes

1. Créez VLAN 50 et configurez les deux ports :
   ```ios
   SW1(config)# vlan 50
   SW1(config-vlan)# name WLAN-LAB
   SW1(config)# interface range gi0/0 - 1
   SW1(config-if-range)# switchport mode access
   SW1(config-if-range)# switchport access vlan 50
   SW1(config-if-range)# no shutdown
   SW1# show vlan brief
   SW1# show interfaces status
   ```
2. Affectez les IP aux VPCS avec `ip 192.0.2.10/24` et
   `ip 192.0.2.20/24`; lancez `PC-MGMT> ping 192.0.2.20`.
3. Relevez `SW1# show mac address-table dynamic`; vérifiez que les deux
   MAC sont apprises sur les ports prévus.
4. Déplacez Gi0/1 dans VLAN 60 et vérifiez l’échec du ping. Restaurez le
   port dans VLAN 50 et confirmez le retour du ping.
5. Écrivez les commandes et preuves nécessaires à un véritable AP
   multi-SSID/taggé, mais marquez cette partie « non testée » : elle dépend
   du modèle et n’est pas reproduite par ces VPCS.

## Résultat, preuve et limites

Les deux hôtes communiquent lorsqu’ils sont dans le VLAN 50 et sont isolés
après le changement de VLAN. Remettez le plan de ports/VLAN, les sorties et
les résultats du ping. GNS3 ne simule ni association Wi-Fi, ni chiffrement,
ni portée radio; cette activité teste uniquement le raccordement Ethernet.

## Dépannage et remise à zéro

Vérifiez port, état, VLAN d’accès et IP. Réaffectez Gi0/1 à VLAN 50, vérifiez
le ping et arrêtez le projet. N’utilisez pas de SSID ou de clé d’un réseau
réel; aucune diffusion radio n’est effectuée.
