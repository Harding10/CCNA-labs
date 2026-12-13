"""Analyse locale de mesures synthétiques, sans dépendance externe."""

import csv
from pathlib import Path
import unittest


FICHIER = Path(__file__).parent / "mesures.csv"
SEUIL_UTILISATION = 85
SEUIL_ERREURS = 5
SEUIL_LATENCE = 30
CRITERES_REQUIS = 2


def charger_mesures():
    with FICHIER.open(encoding="utf-8", newline="") as fichier:
        lignes = list(csv.DictReader(fichier))
    mesures = []
    for ligne in lignes:
        mesures.append({
            "heure": ligne["heure"],
            "interface": ligne["interface"],
            "utilisation": int(ligne["utilisation"]),
            "erreurs_min": int(ligne["erreurs_min"]),
            "latence_ms": int(ligne["latence_ms"]),
        })
    return mesures


def analyser(mesures):
    moyenne = sum(m["utilisation"] for m in mesures) / len(mesures)
    alertes = []
    details = []
    for mesure in mesures:
        criteres = {
            "utilisation": mesure["utilisation"] > SEUIL_UTILISATION,
            "erreurs": mesure["erreurs_min"] > SEUIL_ERREURS,
            "latence": mesure["latence_ms"] > SEUIL_LATENCE,
        }
        details.append((mesure["heure"], criteres))
        if sum(criteres.values()) >= CRITERES_REQUIS:
            alertes.append(mesure["heure"])
    return moyenne, details, alertes


def demonstration():
    mesures = charger_mesures()
    moyenne, details, alertes = analyser(mesures)
    print(f"Utilisation moyenne : {moyenne:.1f}%")
    for heure, criteres in details:
        actifs = [nom for nom, vrai in criteres.items() if vrai]
        print(f"{heure} : critères actifs = {actifs or 'aucun'}")
    print("Alertes :", ", ".join(alertes) if alertes else "aucune")
    assert len(mesures) == 6
    assert moyenne == 65
    assert alertes == ["10:03", "10:04"]


class TelemetrieTests(unittest.TestCase):
    def test_moyenne_et_alertes(self):
        mesures = charger_mesures()
        moyenne, _details, alertes = analyser(mesures)
        self.assertEqual(len(mesures), 6)
        self.assertEqual(moyenne, 65)
        self.assertEqual(alertes, ["10:03", "10:04"])

    def test_mesures_degradation(self):
        mesures = charger_mesures()
        par_heure = {m["heure"]: m for m in mesures}
        self.assertGreater(par_heure["10:02"]["utilisation"],
                           SEUIL_UTILISATION)
        self.assertGreater(par_heure["10:03"]["erreurs_min"], SEUIL_ERREURS)
        self.assertGreater(par_heure["10:03"]["latence_ms"], SEUIL_LATENCE)


if __name__ == "__main__":
    demonstration()
