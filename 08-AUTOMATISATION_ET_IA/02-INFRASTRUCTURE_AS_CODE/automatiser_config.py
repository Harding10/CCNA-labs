"""Déploiement déclaratif simulé, sans connexion à des équipements."""

import json
from pathlib import Path
import unittest


DOSSIER = Path(__file__).parent
INVENTAIRE = DOSSIER / "inventaire.json"
ETAT_SOUHAITE = DOSSIER / "etat_souhaite.json"


def charger_json(chemin):
    with chemin.open(encoding="utf-8") as fichier:
        return json.load(fichier)


def initialiser_etats(inventaire):
    return {
        appareil["id"]: {"banniere": "", "ntp": ""}
        for appareil in inventaire["equipements"]
    }


def appliquer(etats, inventaire, souhaite):
    changements = []
    for appareil in inventaire["equipements"]:
        identifiant = appareil["id"]
        courant = etats[identifiant]
        diff = {
            cle: valeur
            for cle, valeur in souhaite.items()
            if courant.get(cle) != valeur
        }
        if diff:
            courant.update(diff)
            changements.append({"equipement": identifiant, "changements": diff})
    return changements


def verifier(etats, inventaire, souhaite):
    return all(
        all(etats[appareil["id"]].get(cle) == valeur
            for cle, valeur in souhaite.items())
        for appareil in inventaire["equipements"]
    )


def demonstration():
    inventaire = charger_json(INVENTAIRE)
    souhaite = charger_json(ETAT_SOUHAITE)
    etats = initialiser_etats(inventaire)
    premier = appliquer(etats, inventaire, souhaite)
    assert len(premier) == len(inventaire["equipements"])
    assert verifier(etats, inventaire, souhaite)
    second = appliquer(etats, inventaire, souhaite)
    assert second == []
    print("Première exécution :", premier)
    print("Vérification après application : conforme")
    print("Seconde exécution :", second or "aucun changement")
    print("État final :", etats)


class AutomatisationConfigTests(unittest.TestCase):
    def setUp(self):
        self.inventaire = charger_json(INVENTAIRE)
        self.souhaite = charger_json(ETAT_SOUHAITE)
        self.etats = initialiser_etats(self.inventaire)

    def test_inventaire_et_cibles_valides(self):
        appareils = self.inventaire["equipements"]
        self.assertEqual([a["id"] for a in appareils], ["SW1", "SW2", "R1"])
        self.assertEqual(len({a["adresse"] for a in appareils}), 3)
        self.assertTrue(all(a["adresse"].startswith("192.0.2.")
                            for a in appareils))

    def test_application_puis_execution_idempotente(self):
        changements = appliquer(self.etats, self.inventaire, self.souhaite)
        self.assertEqual(len(changements), 3)
        self.assertTrue(verifier(self.etats, self.inventaire, self.souhaite))
        self.assertEqual(appliquer(
            self.etats, self.inventaire, self.souhaite), [])

    def test_derives_corrigees(self):
        appliquer(self.etats, self.inventaire, self.souhaite)
        self.etats["SW2"]["ntp"] = "192.0.2.200"
        changements = appliquer(self.etats, self.inventaire, self.souhaite)
        self.assertEqual([item["equipement"] for item in changements], ["SW2"])
        self.assertTrue(verifier(self.etats, self.inventaire, self.souhaite))


if __name__ == "__main__":
    demonstration()
