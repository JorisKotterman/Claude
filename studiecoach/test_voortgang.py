"""Tests voor het geheugen. Starten: python -m unittest

Deze tests gebruiken geen AI en kosten dus niets.
"""

import tempfile
import unittest
from pathlib import Path

from voortgang import lees_resultaten, maak_samenvatting, voeg_resultaat_toe


class TestVoortgang(unittest.TestCase):
    def setUp(self):
        map_ = tempfile.TemporaryDirectory()
        self.addCleanup(map_.cleanup)
        self.bestand = Path(map_.name) / "voortgang.json"

    def test_begint_leeg(self):
        self.assertEqual(lees_resultaten(self.bestand), [])
        self.assertIn("nog geen resultaten", maak_samenvatting([]))

    def test_telt_scores_per_domein(self):
        voeg_resultaat_toe(self.bestand, 1, "stop_reason", True)
        voeg_resultaat_toe(self.bestand, 1, "hooks versus prompts", False)
        overzicht = maak_samenvatting(lees_resultaten(self.bestand))
        self.assertIn("1 van 2 goed (50%)", overzicht)
        self.assertIn("domein 1: hooks versus prompts", overzicht)
        self.assertIn("Context Management & Reliability: nog niet geoefend", overzicht)

    def test_overschrijft_geen_beschadigd_bestand(self):
        self.bestand.write_text("kapot", encoding="utf-8")
        with self.assertRaises(ValueError):
            voeg_resultaat_toe(self.bestand, 1, "stop_reason", True)
        self.assertEqual(self.bestand.read_text(encoding="utf-8"), "kapot")


if __name__ == "__main__":
    unittest.main()
