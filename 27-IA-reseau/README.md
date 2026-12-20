# IA et réseau — 2 labs

<div align="center">
  <img src="https://img.shields.io/badge/CCNA-200--301-2563EB?style=for-the-badge" alt="CCNA 200-301">
  <img src="https://img.shields.io/badge/TYPE-INDEX-7C3AED?style=for-the-badge" alt="Type index">
  <img src="https://img.shields.io/badge/DOMAINE-CCNA-7C3AED?style=for-the-badge" alt="Domaine ccna">
</div>

Un assistant d'IA peut aider à lire une configuration, expliquer une erreur ou proposer une piste de dépannage. Il peut aussi inventer une commande ou recevoir par erreur des données sensibles. Ces deux labs apprennent à s'en servir **sans danger** et à **vérifier** ce qu'il répond.

## Ordre conseillé

| Lab | Niveau | Ce que tu fais |
|---|---|---|
| [01 — Préparer une sortie avant de la confier à une IA](lab-01-junior-nettoyer-sortie.md) | Junior | Retirer mots de passe, communautés SNMP, clés ; vérifier |
| [02 — Dépanner avec une IA, puis vérifier](lab-02-intermediaire-depanner-avec-ia-verifier.md) | Intermédiaire | Prompt structuré, contrôle de chaque commande proposée |

## Les deux familles d'IA à connaître

| | IA prédictive | IA générative |
|---|---|---|
| Ce qu'elle fait | Prévoit à partir de données (panne probable, trafic futur) | Produit du contenu (texte, commandes, explications) à partir d'une consigne |
| Exemple réseau | Alerte avant qu'un disque ou un lien sature | Explication d'une sortie `show`, brouillon de configuration |
| Risque principal | Fausses alertes, données de mauvaise qualité | Réponse plausible mais fausse (hallucination) |

## Règles à retenir

1. **Ne jamais envoyer de secrets** : mots de passe, clés, communautés SNMP, adresses publiques d'un vrai client.
2. **Ne jamais appliquer une commande sans la comprendre** : une IA peut proposer une commande qui n'existe pas, ou qui coupe ton accès.
3. **Vérifier sur l'équipement** : une réponse d'IA est une hypothèse à tester, pas un résultat.
4. **Commencer par du lecture seule** : les commandes `show` avant toute configuration.

## Plateforme

Aucune maquette obligatoire : les deux labs s'appuient sur des sorties de labs précédents. Tu peux utiliser n'importe quel assistant d'IA.
