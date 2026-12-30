"""Tests für die Fachlogik. Jeder Test arbeitet in einem eigenen Temp-Ordner."""
import json
import os
import tempfile
import unittest
from unittest import mock

import sk_engine
from sk_engine import SKError, Store

NULL_DE = "Alles bleibt, wie es ist"
NULL_EN = "Everything stays as it is"


class Basis(unittest.TestCase):
    """Stellt einen Speicher mit Anna, Ben, Mia und Tom bereit."""

    namen = ("Anna", "Ben", "Mia", "Tom")

    def setUp(self):
        ordner = tempfile.TemporaryDirectory()
        self.addCleanup(ordner.cleanup)
        self.path = os.path.join(ordner.name, "unter", "data.json")
        self.store = self.oeffnen()
        self.p = {n: self.store.add_profile(n, "#2D6CDF") for n in self.namen}

    def oeffnen(self):
        return Store(self.path, reserved_titles=(NULL_DE, NULL_EN))

    def fehler(self, code, func, *args, **kwargs):
        with self.assertRaises(SKError) as ctx:
            func(*args, **kwargs)
        self.assertEqual(ctx.exception.code, code)
        return ctx.exception


class ProfilTests(Basis):
    def test_name_wird_bereinigt_und_ist_pflicht(self):
        pid = self.store.add_profile("  Oma   Lore ", "#d64545")
        self.assertEqual(self.store.profiles()[-1],
                         {"id": pid, "name": "Oma Lore", "color": "#D64545"})
        for leer in ("", "   ", "\u200b", None):
            self.fehler("profile_name_empty", self.store.add_profile, leer, "#D64545")

    def test_name_eindeutig_ohne_gross_klein_und_rand(self):
        self.fehler("profile_name_taken", self.store.add_profile, "  aNNa ", "#D64545")
        self.fehler("profile_name_taken", self.store.update_profile, self.p["Ben"], name="MIA")
        self.store.update_profile(self.p["Ben"], name="BEN")
        self.assertEqual(self.store.profiles()[1]["name"], "BEN")

    def test_name_zu_lang_und_farbe_ungueltig(self):
        self.fehler("profile_name_too_long", self.store.add_profile, "x" * 21, "#D64545")
        for farbe in ("rot", "#12345", "", None):
            self.fehler("profile_color_invalid", self.store.add_profile, "Neu", farbe)

    def test_hoechstens_zehn(self):
        for i in range(6):
            self.store.add_profile("P%d" % i, "#D64545")
        self.fehler("too_many_profiles", self.store.add_profile, "Elf", "#D64545")

    def test_aendern_und_loeschen(self):
        self.store.update_profile(self.p["Tom"], color="#2E9E5B")
        self.assertEqual(self.store.profiles()[3]["color"], "#2E9E5B")
        self.store.delete_profile(self.p["Tom"])
        self.assertEqual([p["name"] for p in self.store.profiles()], ["Anna", "Ben", "Mia"])
        self.fehler("profile_unknown", self.store.delete_profile, self.p["Tom"])

    def test_rueckgaben_sind_kopien(self):
        self.store.profiles()[0]["name"] = "Kaputt"
        self.assertEqual(self.store.profiles()[0]["name"], "Anna")
