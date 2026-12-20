**Niveau de difficulté : Intermédiaire**

# TP — Commandes réseau avec Ansible : interroger une sortie fictive

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-GUIDE-059669?style=for-the-badge" alt="Type guide">
  <img src="https://img.shields.io/badge/DOMAINE-AUTOMATION-7C3AED?style=for-the-badge" alt="Domaine automation">
</div>

## Objectifs
- Différencier collecte en lecture seule et configuration.
- Parser une sortie IOS d’exemple sans envoyer de commandes à un routeur.
- Produire un résultat structuré et signaler les limites d’un parsing textuel.

## Prérequis
Comprendre `show ip interface brief`; Python de base recommandé. Ansible facultatif.

## Matériel et données
Fichier texte local `sortie.txt` contenant :
```text
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0      192.0.2.1       YES manual up                    up
GigabitEthernet0/1      unassigned      YES unset  administratively down down
```

## Étapes
1. Enregistrez cette sortie fictive dans le fichier local `sortie.txt`.
2. Identifiez manuellement les interfaces, adresses et états; concluez que `G0/0` est opérationnelle et `G0/1` sans IP et arrêtée administrativement.
3. Avec Ansible facultatif, créez un play localhost utilisant `ansible.builtin.command: cat sortie.txt` et `register: result`, puis affichez `result.stdout`. La commande ne lit que le fichier local.
4. Vous pouvez extraire les lignes d’interface ainsi :
   ```python
   lignes = open("sortie.txt", encoding="utf-8").read().splitlines()[1:]
   interfaces = [ligne.split() for ligne in lignes if ligne.strip()]
   print([(champs[0], champs[1], champs[4], champs[5]) for champs in interfaces])
   ```
5. Vérifiez les résultats contre le tableau manuel. Notez que le découpage par espaces est fragile si la sortie ou les noms changent; un format structuré est préférable lorsqu’il existe.
6. Indiquez la commande IOS qu’un opérateur pourrait demander en lecture seule (`show ip interface brief`) et distinguez-la d’une commande de configuration. Ne ciblez aucun équipement.

## Validation / résultat attendu
Deux interfaces parsées; états attendus `up/up` et `administratively down/down`; aucune session réseau ni commande de configuration n’a été exécutée.

## Livrable
`sortie.txt`, playbook ou script local, tableau de résultats et note sur les limites du parsing.

## Atelier GNS3 — Mise en contexte pratique

- **Scénario :** L’opérateur doit interpréter une sortie IOS capturée sans session distante et sans exécuter de commande de configuration.
- **Topologie :** dans GNS3, créez `VPCS-A — R1 (IOSv)`. Reliez le VPCS à `G0/0` et choisissez `192.0.2.0/24` (documentation). Sur R1 :
  ```text
  configure terminal
  hostname R1
  interface GigabitEthernet0/0
   ip address 192.0.2.1 255.255.255.0
   no shutdown
  end
  ```
  Sur VPCS-A : `ip 192.0.2.10/24 192.0.2.1`. Vérifiez avant l’activité : `show ip interface brief` doit afficher G0/0 `up/up`, puis `ping 192.0.2.1` doit répondre.
- **Étapes :** Dans GNS3, configurez VPCS-A–R1 IOSv et exécutez à la console `show ip interface brief`; recopiez cette sortie dans `sortie.txt` en remplaçant les adresses de documentation si besoin. Rejouez le parsing local déjà montré dans la leçon, ou le play localhost `cat sortie.txt`; ne configurez pas IOS via Ansible.
- **Vérification / attendu :** `show ip interface brief` et `show running-config interface g0/0` doivent toujours correspondre à l’état de base; depuis VPCS-A, `ping 192.0.2.1` reste concluant. Attendu : deux lignes identifiées avec état/protocole attendus et aucune commande réseau exécutée par l’outil. Si le parseur échoue, comparez les colonnes, en-tête et espaces de la sortie; ne modifiez pas l’équipement. Restaurez le fichier d’exemple.
