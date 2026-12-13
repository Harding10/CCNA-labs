"""Simulation en mémoire d'une politique réseau pilotée par contrôleur."""

import unittest


POLITIQUE = {"vlan_invites": 30}


class Equipement:
    def __init__(self, nom):
        self.nom = nom
        self.politique = {}


def appliquer_politique(equipements, intention):
    """Représente le canal de gestion vers chaque équipement."""
    for equipement in equipements:
        equipement.politique.update(intention)


def chemin_donnees(source, destination):
    """Le contrôleur n'est pas ajouté au chemin du trafic utilisateur."""
    return [source, "SW1", "SW2", destination]


def demonstration():
    equipements = [Equipement("SW1"), Equipement("SW2")]
    print("État initial :", {e.nom: e.politique for e in equipements})
    print("Intention northbound :", POLITIQUE)
    appliquer_politique(equipements, POLITIQUE)
    print("État après application :",
          {e.nom: e.politique for e in equipements})
    chemin = chemin_donnees("PC-A", "PC-B")
    print("Chemin de données :", " -> ".join(chemin))
    assert all(e.politique == POLITIQUE for e in equipements)
    assert chemin == ["PC-A", "SW1", "SW2", "PC-B"]
    assert "CONTROLEUR" not in chemin


class ControleurLocalTests(unittest.TestCase):
    def test_politique_appliquee_a_tous_les_equipements(self):
        equipements = [Equipement("SW1"), Equipement("SW2")]
        appliquer_politique(equipements, POLITIQUE)
        self.assertTrue(all(e.politique == POLITIQUE for e in equipements))

    def test_controleur_absent_du_chemin_de_donnees(self):
        self.assertEqual(
            chemin_donnees("PC-A", "PC-B"),
            ["PC-A", "SW1", "SW2", "PC-B"],
        )


if __name__ == "__main__":
    demonstration()
