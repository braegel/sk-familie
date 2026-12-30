"""Tests für die Fachlogik. Jeder Test arbeitet in einem eigenen Temp-Ordner."""
import datetime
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


class SpeicherTests(Basis):
    def test_roundtrip(self):
        self.store.add_profile("Jörg 🍕", "#D64545")
        self.assertEqual(self.oeffnen().profiles(), self.store.profiles())
        with open(self.path, encoding="utf-8") as datei:
            roh = datei.read()
        self.assertIn("Jörg 🍕", roh)
        self.assertEqual(json.loads(roh)["schema_version"], sk_engine.SCHEMA_VERSION)

    def test_pfad_aus_umgebung(self):
        ziel = os.path.join(os.path.dirname(self.path), "andere.json")
        with mock.patch.dict(os.environ, {"SK_FAMILY_DATA": ziel}):
            Store().add_profile("Uli", "#D64545")
        self.assertTrue(os.path.exists(ziel))
        with mock.patch.dict(os.environ):
            os.environ.pop("SK_FAMILY_DATA", None)
            self.assertEqual(sk_engine.default_path(), os.path.join(
                os.path.expanduser("~"), ".sk_family", "data.json"))

    def test_atomar_alte_datei_bleibt_bei_fehler(self):
        with open(self.path, "rb") as datei:
            vorher = datei.read()
        with mock.patch("sk_engine.os.replace", side_effect=OSError("voll")):
            self.fehler("save_failed", self.store.add_profile, "Neu", "#D64545")
        with open(self.path, "rb") as datei:
            self.assertEqual(datei.read(), vorher)
        self.assertEqual(os.listdir(os.path.dirname(self.path)), ["data.json"])
        self.assertEqual(len(self.store.profiles()), 4, "Speicherstand muss zurückgerollt sein")

    def test_temp_datei_liegt_im_selben_ordner(self):
        with mock.patch("sk_engine.os.replace", wraps=os.replace) as ersetzen:
            self.store.add_profile("Neu", "#D64545")
        quelle, ziel = ersetzen.call_args[0]
        self.assertEqual(os.path.dirname(quelle), os.path.dirname(ziel))

    def test_beschaedigte_datei_wird_gesichert(self):
        kaputt = [b"{kein json", b"\xff\xfe\x00", b"[]", b"null", b"", b'{"schema_version": 1}',
                  b'{"schema_version": 99, "profiles": []}', b"[" * 200000]
        for inhalt in kaputt:
            with self.subTest(inhalt=inhalt[:20]):
                with open(self.path, "wb") as datei:
                    datei.write(inhalt)
                store = self.oeffnen()
                self.assertEqual(store.profiles(), [])
                self.assertIn("data.json.defekt-", store.recovered)
                with open(store.recovered, "rb") as datei:
                    self.assertEqual(datei.read(), inhalt)
        reste = [n for n in os.listdir(os.path.dirname(self.path)) if "defekt" in n]
        self.assertEqual(len(reste), len(kaputt), "keine Sicherung darf eine andere ersetzen")

    def test_unlesbare_datei_gilt_nicht_als_defekt(self):
        with mock.patch("sk_engine.open", side_effect=PermissionError, create=True):
            self.fehler("load_failed", self.oeffnen)
        self.assertEqual(len(self.oeffnen().profiles()), 4)

    def test_neue_datei_ist_kein_defekt(self):
        self.assertIsNone(self.oeffnen().recovered)


class EinstellungsTests(Basis):
    def test_standardwerte(self):
        self.assertEqual(self.store.settings(), {
            "language": "de", "default_scale": "quick", "threshold": 8,
            "default_visibility": "hidden"})

    def test_aendern_und_behalten(self):
        self.store.update_settings(language="en", threshold=5, default_scale="exact",
                                   default_visibility="live")
        self.assertEqual(self.oeffnen().settings()["threshold"], 5)
        self.assertEqual(self.oeffnen().settings()["language"], "en")

    def test_ungueltige_werte(self):
        for schlecht in ({"language": "fr"}, {"threshold": 0}, {"threshold": 11},
                         {"threshold": True}, {"threshold": "8"}, {"default_scale": "x"},
                         {"default_visibility": None}, {"quatsch": 1}):
            with self.subTest(schlecht):
                self.fehler("setting_invalid", self.store.update_settings, **schlecht)
        self.fehler("setting_invalid", self.store.update_settings, language="en", threshold=99)
        self.assertEqual(self.store.settings()["language"], "de", "ganz oder gar nicht")


class SammelTests(Basis):
    def setUp(self):
        super().setUp()
        self.d = self.store.create_decision("Was machen wir am Samstag?")

    def titel(self):
        return [v["title"] for v in self.store.decision(self.d)["proposals"]]

    def null_id(self):
        return [v["id"] for v in self.store.decision(self.d)["proposals"] if v["null"]][0]

    def test_neue_entscheidung_vorbelegt(self):
        d = self.store.decision(self.d)
        self.assertEqual(d["phase"], "collect")
        self.assertEqual(d["present"], list(self.p.values()), "alle sind vorausgewählt")
        self.assertEqual((d["scale"], d["visibility"], d["round"]), ("quick", "hidden", 1))
        self.store.update_settings(default_scale="exact", default_visibility="live")
        d = self.store.decision(self.store.create_decision())
        self.assertEqual((d["scale"], d["visibility"], d["question"]), ("exact", "live", ""))

    def test_null_loesung_automatisch_und_geschuetzt(self):
        vorschlaege = self.store.decision(self.d)["proposals"]
        self.assertEqual([v["null"] for v in vorschlaege], [True])
        self.fehler("null_protected", self.store.delete_proposal, self.d, self.null_id())
        self.fehler("null_protected", self.store.update_proposal, self.d, self.null_id(), title="X")

    def test_vorschlag_anlegen_aendern_loeschen(self):
        a = self.store.add_proposal(self.d, " Kino ", " im  Ort ", self.p["Tom"])
        b = self.store.add_proposal(self.d, "Wandern")
        v = self.store.decision(self.d)["proposals"]
        self.assertEqual([x["title"] for x in v], ["Kino", "Wandern", ""], "Null-Lösung steht am Ende")
        self.assertEqual((v[0]["description"], v[0]["author"], v[1]["author"]),
                         ("im Ort", self.p["Tom"], None))
        self.store.update_proposal(self.d, a, title="KINO", description="", author=None)
        v = self.store.decision(self.d)["proposals"][0]
        self.assertEqual((v["title"], v["description"], v["author"]), ("KINO", "", None))
        self.store.delete_proposal(self.d, b)
        self.assertEqual(self.titel(), ["KINO", ""])
        self.fehler("proposal_unknown", self.store.delete_proposal, self.d, b)

    def test_titel_pflicht_keine_dubletten(self):
        self.store.add_proposal(self.d, "Kino")
        b = self.store.add_proposal(self.d, "Wandern")
        self.fehler("proposal_title_empty", self.store.add_proposal, self.d, "  ")
        self.fehler("proposal_title_taken", self.store.add_proposal, self.d, " kino ")
        self.fehler("proposal_title_taken", self.store.update_proposal, self.d, b, title="KINO")
        self.fehler("proposal_title_taken", self.store.add_proposal, self.d, NULL_DE.upper())
        self.fehler("proposal_title_taken", self.store.add_proposal, self.d, NULL_EN)
        self.fehler("proposal_title_too_long", self.store.add_proposal, self.d, "x" * 81)
        self.fehler("description_too_long", self.store.add_proposal, self.d, "A", "x" * 301)
        self.fehler("profile_unknown", self.store.add_proposal, self.d, "A", "", "niemand")

    def test_frage_setzen(self):
        self.store.set_question(self.d, "  Wohin? ")
        self.assertEqual(self.store.decision(self.d)["question"], "Wohin?")
        self.fehler("question_too_long", self.store.set_question, self.d, "x" * 141)

    def test_offene_entscheidungen_und_loeschen(self):
        neu = self.store.create_decision("Zweite")
        self.assertEqual([d["id"] for d in self.store.open_decisions()], [neu, self.d])
        self.store.delete_decision(neu)
        self.fehler("decision_unknown", self.store.decision, neu)
        self.assertEqual(len(self.oeffnen().open_decisions()), 1)

    def test_skala_und_sichtbarkeit_waehlen(self):
        self.store.set_scale(self.d, "exact")
        self.store.set_visibility(self.d, "live")
        d = self.store.decision(self.d)
        self.assertEqual((d["scale"], d["visibility"]), ("exact", "live"))
        self.fehler("setting_invalid", self.store.set_scale, self.d, "x")
        self.fehler("setting_invalid", self.store.set_visibility, self.d, "x")

    def test_loeschschutz_fuer_profile(self):
        self.fehler("profile_in_use", self.store.delete_profile, self.p["Tom"])
        self.store.set_present(self.d, self.p["Tom"], False)
        v = self.store.add_proposal(self.d, "Kino", author=self.p["Tom"])
        self.fehler("profile_in_use", self.store.delete_profile, self.p["Tom"])
        self.store.update_proposal(self.d, v, author=None)
        self.store.delete_profile(self.p["Tom"])

    def test_anwesenheit_behaelt_reihenfolge(self):
        self.store.set_present(self.d, self.p["Anna"], False)
        self.store.set_present(self.d, self.p["Anna"], False)
        self.assertNotIn(self.p["Anna"], self.store.decision(self.d)["present"])
        self.store.set_present(self.d, self.p["Anna"], True)
        self.assertEqual(self.store.decision(self.d)["present"], list(self.p.values()))


# Werte aus den Abnahmeszenarien: Reihenfolge Anna, Ben, Mia
SZENARIO_1 = {"Schwimmbad": (0, 2, 0), "Wandern": (1, 1, 2), "Kino": (1, 0, 1), "": (1, 1, 1)}
SZENARIO_2 = {"Schwimmbad": (0, 9, 1), "Wandern": (4, 3, 8), "Kino": (2, 3, 4), "": (5, 5, 6)}


class BewertungsBasis(Basis):
    """Entscheidung mit drei Vorschlägen; Tom ist nicht dabei."""

    def setUp(self):
        super().setUp()
        self.d = self.anlegen()

    def anlegen(self, scale="quick", visibility="hidden", start=True):
        d = self.store.create_decision("Was machen wir am Samstag?")
        self.store.set_scale(d, scale)
        self.store.set_visibility(d, visibility)
        for titel in ("Schwimmbad", "Wandern", "Kino"):
            self.store.add_proposal(d, titel)
        self.store.set_present(d, self.p["Tom"], False)
        if start:
            self.store.start_rating(d)
        return d

    def schreibe(self, aendern, encoding="utf-8"):
        with open(self.path, encoding="utf-8") as datei:
            daten = json.load(datei)
        aendern(daten)
        with open(self.path, "w", encoding=encoding) as datei:
            json.dump(daten, datei)
        return self.oeffnen()

    def v(self, titel, d=None):
        """id eines Vorschlags; "" steht für die Null-Lösung."""
        return {x["title"]: x["id"] for x in self.store.decision(d or self.d)["proposals"]}[titel]

    def fuellen(self, tabelle, d=None, wer=("Anna", "Ben", "Mia")):
        d = d or self.d
        for titel, werte in tabelle.items():
            for name, wert in zip(("Anna", "Ben", "Mia"), werte):
                if name in wer:
                    self.store.rate(d, self.p[name], self.v(titel, d), wert)


class PhasenTests(BewertungsBasis):
    def test_voraussetzungen_fuer_bewerten(self):
        d = self.store.create_decision()
        self.fehler("question_empty", self.store.start_rating, d)
        self.store.set_question(d, "Wohin?")
        self.fehler("no_own_proposal", self.store.start_rating, d)
        self.store.add_proposal(d, "Kino")
        for n in ("Ben", "Mia", "Tom"):
            self.store.set_present(d, self.p[n], False)
        self.fehler("too_few_present", self.store.start_rating, d)
        self.store.set_present(d, self.p["Ben"], True)
        self.store.start_rating(d)
        self.assertEqual(self.store.decision(d)["phase"], "rate")

    def test_vorschlaege_sind_beim_bewerten_fest(self):
        kino = self.v("Kino")
        self.fehler("not_collecting", self.store.add_proposal, self.d, "Neu")
        self.fehler("not_collecting", self.store.update_proposal, self.d, kino, title="Neu")
        self.fehler("not_collecting", self.store.delete_proposal, self.d, kino)
        self.fehler("not_collecting", self.store.set_question, self.d, "Neu")
        self.fehler("not_collecting", self.store.start_rating, self.d)

    def test_zurueck_nur_ohne_bewertung(self):
        self.store.back_to_collect(self.d)
        self.assertEqual(self.store.decision(self.d)["phase"], "collect")
        self.fehler("not_rating", self.store.back_to_collect, self.d)
        self.store.start_rating(self.d)
        self.store.rate(self.d, self.p["Anna"], self.v("Kino"), 0)
        self.fehler("already_rated", self.store.back_to_collect, self.d)

    def test_skala_und_sichtbarkeit_nach_erster_bewertung_fest(self):
        self.store.set_scale(self.d, "exact")
        self.store.rate(self.d, self.p["Anna"], self.v("Kino"), 7)
        self.fehler("scale_locked", self.store.set_scale, self.d, "quick")
        self.fehler("visibility_locked", self.store.set_visibility, self.d, "live")


class BewertenTests(BewertungsBasis):
    def test_nur_anwesende_nur_beim_bewerten(self):
        self.fehler("person_not_present", self.store.rate, self.d, self.p["Tom"], self.v("Kino"), 1)
        self.fehler("person_not_present", self.store.rate, self.d, "x", self.v("Kino"), 1)
        self.fehler("proposal_unknown", self.store.rate, self.d, self.p["Ben"], "x", 1)
        d = self.anlegen(start=False)
        self.fehler("not_rating", self.store.rate, d, self.p["Ben"], self.v("Kino", d), 1)

    def test_nur_ganzzahlen_der_skala(self):
        kino, genau = self.v("Kino"), self.anlegen("exact")
        for wert in (-1, 3, 1.0, "1", True, None):
            self.fehler("rating_invalid", self.store.rate, self.d, self.p["Ben"], kino, wert)
        for wert in (-1, 11, 9.5):
            self.fehler("rating_invalid", self.store.rate, genau, self.p["Ben"], self.v("Kino", genau), wert)
        self.store.rate(genau, self.p["Ben"], self.v("Kino", genau), 10)

    def test_ueberschreibbar(self):
        self.store.rate(self.d, self.p["Ben"], self.v("Kino"), 1)
        self.store.rate(self.d, self.p["Ben"], self.v("Kino"), 2)
        self.assertEqual(self.store.own_ratings(self.d, self.p["Ben"]), {self.v("Kino"): 2})

    def test_fortschritt(self):
        self.fuellen(SZENARIO_1, wer=("Ben",))
        self.store.rate(self.d, self.p["Mia"], self.v("Kino"), 1)
        self.assertEqual(self.store.progress(self.d), {
            "done": [self.p["Ben"]], "open": [self.p["Anna"], self.p["Mia"]],
            "next": self.p["Anna"], "rated": 5, "total": 12, "complete": False})
        self.fuellen(SZENARIO_1)
        f = self.store.progress(self.d)
        self.assertEqual((f["complete"], f["next"], f["rated"]), (True, None, 12))


class AnwesenheitsTests(BewertungsBasis):
    def test_ohne_stimme_frei_aenderbar(self):
        self.store.set_present(self.d, self.p["Tom"], True)
        self.assertIn(self.p["Tom"], self.store.progress(self.d)["open"])
        self.store.set_present(self.d, self.p["Tom"], False)
        self.assertNotIn(self.p["Tom"], self.store.decision(self.d)["present"])

    def test_mit_stimme_nur_nach_bestaetigung(self):
        self.store.rate(self.d, self.p["Mia"], self.v("Kino"), 1)
        fehler = self.fehler("person_has_ratings", self.store.set_present, self.d, self.p["Mia"], False)
        self.assertEqual(fehler.details["name"], "Mia")
        self.store.set_present(self.d, self.p["Mia"], False, drop_ratings=True)
        self.assertEqual(self.store.own_ratings(self.d, self.p["Mia"]), {})
        self.store.back_to_collect(self.d)

    def test_entfernen_macht_abschluss_moeglich(self):
        self.fuellen(SZENARIO_1, wer=("Anna", "Ben"))
        self.store.rate(self.d, self.p["Mia"], self.v("Kino"), 1)
        self.assertFalse(self.store.progress(self.d)["complete"])
        self.store.set_present(self.d, self.p["Mia"], False, drop_ratings=True)
        self.assertTrue(self.store.progress(self.d)["complete"])

    def test_auch_bei_zweien_kann_jemand_gehen(self):
        self.store.set_present(self.d, self.p["Mia"], False)
        self.fuellen(SZENARIO_1, wer=("Anna",))
        self.store.set_present(self.d, self.p["Ben"], False)
        self.assertTrue(self.store.progress(self.d)["complete"])

    def test_letzte_person_bleibt(self):
        for name in ("Mia", "Ben"):
            self.store.set_present(self.d, self.p[name], False)
        self.fehler("last_person", self.store.set_present, self.d, self.p["Anna"], False)


class AuswertungsTests(BewertungsBasis):
    def zeilen(self, e):
        return {z["title"]: z for z in e["rows"]}

    def test_szenario_1_summe_rang_gleichstand(self):
        self.fuellen(SZENARIO_1)
        e = self.store.evaluate(self.d)
        z = self.zeilen(e)
        self.assertTrue(e["complete"])
        self.assertEqual({t: (x["sum"], x["rank"]) for t, x in z.items()},
                         {"Schwimmbad": (2, 1), "Wandern": (4, 4), "Kino": (2, 1), "": (3, 3)})
        self.assertEqual(e["winners"], [self.v("Schwimmbad"), self.v("Kino")])
        self.assertEqual([(s["title"], s["name"], s["value"]) for s in e["strong"]],
                         [("Schwimmbad", "Ben", 2), ("Wandern", "Mia", 2)])

    def test_abwesende_haben_nicht_abgestimmt(self):
        self.fuellen(SZENARIO_1)
        e = self.store.evaluate(self.d)
        self.assertEqual([p["name"] for p in e["absent"]], ["Tom"])
        self.assertEqual([p["name"] for p in e["people"]], ["Anna", "Ben", "Mia"])
        self.assertNotIn(self.p["Tom"], e["rows"][0]["values"])

    def test_szenario_2_grosser_widerstand_ab_schwelle(self):
        d = self.anlegen("exact", "live")
        self.fuellen(SZENARIO_2, d)
        e = self.store.evaluate(d)
        self.assertEqual({t: (x["sum"], x["rank"]) for t, x in self.zeilen(e).items()},
                         {"Schwimmbad": (10, 2), "Wandern": (15, 3), "Kino": (9, 1), "": (16, 4)})
        self.assertEqual([(s["title"], s["name"]) for s in e["strong"]],
                         [("Schwimmbad", "Ben"), ("Wandern", "Mia")])
        self.store.update_settings(threshold=10)
        self.assertEqual(self.store.evaluate(d)["strong"], [])

    def test_gewinner_steht_bei_nachfragen_zuerst(self):
        self.fuellen({"Schwimmbad": (2, 2, 2), "Wandern": (1, 1, 1), "Kino": (0, 0, 2), "": (2, 0, 1)})
        self.assertEqual([s["title"] for s in self.store.evaluate(self.d)["strong"]][0], "Kino")

    def test_schwelle_gilt_nicht_fuer_schnell(self):
        self.store.update_settings(threshold=1)
        self.fuellen(SZENARIO_1)
        self.assertEqual(len(self.store.evaluate(self.d)["strong"]), 2)

    def test_verdeckt_bis_alle_fertig(self):
        self.fuellen(SZENARIO_1, wer=("Anna", "Ben"))
        for name in ("Schwimmbad", "Wandern", "Kino"):
            self.store.rate(self.d, self.p["Mia"], self.v(name), 0)
        e = self.store.evaluate(self.d)
        self.assertFalse(e["complete"])
        for z in e["rows"]:
            self.assertEqual(set(z["values"].values()), {None})
            self.assertEqual((z["sum"], z["rank"], z["winner"]), (None, None, False))
        self.assertEqual((e["strong"], e["winners"]), ([], []))
        self.store.rate(self.d, self.p["Mia"], self.v(""), 0)
        self.assertEqual(self.zeilen(self.store.evaluate(self.d))["Schwimmbad"]["values"][self.p["Ben"]], 2)

    def test_live_zwischenstand_ohne_summe_und_rang(self):
        d = self.anlegen("exact", "live")
        for name in ("Anna", "Ben", "Mia"):
            self.store.rate(d, self.p[name], self.v("Wandern", d), 5)
        self.store.rate(d, self.p["Anna"], self.v("Kino", d), 0)
        z = self.zeilen(self.store.evaluate(d))
        self.assertEqual(z["Kino"]["values"], {self.p["Anna"]: 0, self.p["Ben"]: None, self.p["Mia"]: None})
        self.assertEqual((z["Kino"]["sum"], z["Kino"]["rank"]), (None, None))
        self.assertEqual((z["Wandern"]["sum"], z["Wandern"]["rank"]), (15, 1))
        self.assertEqual(self.store.evaluate(d)["winners"], [], "Gewinner erst am Ende")

    def test_nicht_auswertbar_beim_sammeln(self):
        d = self.anlegen(start=False)
        self.assertFalse(self.store.evaluate(d)["complete"])


class SammeleingabeTests(BewertungsBasis):
    def test_leere_felder_aendern_nichts(self):
        a, b, kino, wandern = self.p["Anna"], self.p["Ben"], self.v("Kino"), self.v("Wandern")
        self.store.rate(self.d, a, kino, 1)
        self.store.rate_many(self.d, {a: {kino: "", wandern: " 2 "}, b: {kino: None, wandern: 0}})
        self.assertEqual(self.store.own_ratings(self.d, a), {kino: 1, wandern: 2})
        self.assertEqual(self.store.own_ratings(self.d, b), {wandern: 0})

    def test_ganz_oder_gar_nicht(self):
        a, b, kino, wandern = self.p["Anna"], self.p["Ben"], self.v("Kino"), self.v("Wandern")
        for schlecht in ("3", "x", "-1", "1.5", "²", "1 1", True):
            with self.subTest(schlecht):
                f = self.fehler("rating_invalid", self.store.rate_many, self.d,
                                {a: {kino: 1, wandern: schlecht}, b: {kino: "9"}})
                self.assertEqual(f.details["fields"], [(a, wandern), (b, kino)])
                self.assertEqual(self.store.progress(self.d)["rated"], 0)

    def test_nur_anwesende(self):
        self.fehler("person_not_present", self.store.rate_many, self.d,
                    {self.p["Tom"]: {self.v("Kino"): 1}})


class ArchivTests(BewertungsBasis):
    def test_abschluss_erst_wenn_alle_fertig(self):
        self.fuellen(SZENARIO_1, wer=("Anna", "Ben"))
        self.fehler("not_complete", self.store.close, self.d)
        self.fehler("not_complete", self.store.close, self.anlegen(start=False))
        self.fuellen(SZENARIO_1)
        aid = self.store.close(self.d)
        self.fehler("decision_unknown", self.store.decision, self.d)
        self.fehler("decision_unknown", self.store.rate, self.d, self.p["Anna"], "x", 1)
        self.assertEqual([a["id"] for a in self.store.archive()], [aid])
        self.assertEqual(self.store.archived(aid)["status"], "done")

    def test_snapshot_bleibt_nach_umbenennung(self):
        d = self.anlegen("exact", "live")
        self.fuellen(SZENARIO_2, d)
        aid = self.store.close(d)
        vorher, ergebnis = self.store.archived(aid), self.store.evaluate_archived(aid)
        for name in ("Ben", "Tom"):
            self.store.update_profile(self.p[name], name=name + "2", color="#000000")
        self.store.update_settings(threshold=2, language="en", default_scale="quick")
        neu = self.oeffnen()
        self.assertEqual(neu.archived(aid), vorher)
        self.assertEqual(neu.evaluate_archived(aid), ergebnis)
        self.assertEqual(ergebnis["threshold"], 8)
        self.assertEqual([s["name"] for s in ergebnis["strong"]], ["Ben", "Mia"])
        self.assertEqual([p["name"] for p in ergebnis["absent"]], ["Tom"])
        self.assertEqual(ergebnis["winners"], [self.vorschlag(vorher, "Kino")])
        self.assertEqual(vorher["question"], "Was machen wir am Samstag?")
        self.assertRegex(vorher["closed"], r"^\d{4}-\d\d-\d\dT")

    @staticmethod
    def vorschlag(snapshot, titel):
        return {v["title"]: v["id"] for v in snapshot["proposals"]}[titel]

    def test_loeschschutz_durch_archiv(self):
        d = self.anlegen(start=False)
        self.store.delete_decision(self.d)
        self.store.update_proposal(d, self.v("Kino", d), author=self.p["Tom"])
        self.store.start_rating(d)
        self.fuellen(SZENARIO_1, d)
        aid = self.store.close(d)
        self.fehler("profile_in_use", self.store.delete_profile, self.p["Ben"])
        self.fehler("profile_in_use", self.store.delete_profile, self.p["Tom"])
        self.assertEqual(self.store.archived(aid)["proposals"][2]["author_name"], "Tom")

    def test_nur_abwesend_ist_loeschbar(self):
        self.fuellen(SZENARIO_1)
        aid = self.store.close(self.d)
        self.store.delete_profile(self.p["Tom"])
        self.assertEqual([p["name"] for p in self.store.evaluate_archived(aid)["absent"]], ["Tom"])

    def test_unbekannt(self):
        self.fehler("decision_unknown", self.store.archived, "x")


class NeueRundeTests(BewertungsBasis):
    def pruefe_runde(self, neu, alt):
        d = self.store.decision(neu)
        self.assertEqual((d["phase"], d["ratings"], d["round"], d["previous"]), ("collect", {}, 2, alt))
        self.assertEqual(d["question"], "Was machen wir am Samstag?")
        self.assertEqual(d["present"], [self.p[n] for n in ("Anna", "Ben", "Mia")])
        self.assertEqual([v["title"] for v in d["proposals"]], ["Schwimmbad", "Wandern", "Kino", ""])
        self.assertTrue(d["proposals"][-1]["null"])
        return d

    def test_aus_offenem_ergebnis_wird_weitergefuehrt(self):
        d = self.anlegen("exact", "live")
        self.fuellen(SZENARIO_2, d)
        neu = self.store.new_round(d)
        runde = self.pruefe_runde(neu, d)
        self.assertEqual((runde["scale"], runde["visibility"]), ("exact", "live"))
        self.assertEqual(self.store.archived(d)["status"], "continued")
        e = self.store.evaluate_archived(d)
        self.assertEqual((e["winners"], [z["rank"] for z in e["rows"]]), ([], [None] * 4))
        self.assertEqual(e["rows"][0]["sum"], 10)
        self.store.update_proposal(neu, self.v("Schwimmbad", neu), title="Schwimmbad, nur eine Stunde")
        self.assertEqual(self.store.archived(d)["proposals"][0]["title"], "Schwimmbad")

    def test_aus_archiv_bleibt_abgeschlossen(self):
        self.fuellen(SZENARIO_1)
        aid = self.store.close(self.d)
        self.pruefe_runde(self.store.new_round(aid), aid)
        self.assertEqual(self.store.archived(aid)["status"], "done")
        self.assertEqual(len(self.store.evaluate_archived(aid)["winners"]), 2)

    def test_nicht_vor_dem_ergebnis_und_nicht_aus_weitergefuehrter(self):
        self.fehler("not_complete", self.store.new_round, self.d)
        self.fuellen(SZENARIO_1)
        self.store.new_round(self.d)
        self.fehler("round_continued", self.store.new_round, self.d)


class KonsentTests(BewertungsBasis):
    """Alle fragen: Ein Vorschlag gilt, wenn niemand mehr Nein sagt."""

    def regel(self, text="Handy weg beim Essen"):
        d = self.store.create_decision("Handys am Tisch?")
        self.store.set_method(d, "consent")
        self.store.add_proposal(d, text, "Auch für Eltern")
        self.store.set_present(d, self.p["Tom"], False)
        self.store.start_rating(d)
        return d

    def ja(self, d, *namen):
        for name in namen:
            self.store.answer(d, self.p[name], True)

    def test_alle_ja(self):
        d = self.regel()
        self.assertEqual(self.store.decision(d)["phase"], "consent")
        self.fehler("not_complete", self.store.close, d)
        self.ja(d, "Anna", "Ben")
        stand = self.store.consent_progress(d)
        self.assertEqual((stand["rated"], stand["total"], stand["next"], stand["complete"]),
                         (2, 3, self.p["Mia"], False))
        self.ja(d, "Mia")
        self.store.close(d, review_days=28)
        a = self.oeffnen().archived(d)
        self.assertEqual(a["consent"]["text"], "Handy weg beim Essen")
        faellig = datetime.date.today() + datetime.timedelta(days=28)
        self.assertEqual(a["review"], faellig.isoformat())
        self.assertEqual(self.store.due_reviews(), [])
        self.assertEqual([x["id"] for x in self.store.due_reviews(faellig.isoformat())], [d])
        self.store.clear_review(d)
        self.assertEqual(self.store.due_reviews(faellig.isoformat()), [])

    def test_nein_haelt_an_bis_der_vorschlag_passt(self):
        d = self.regel()
        self.fehler("reason_empty", self.store.answer, d, self.p["Ben"], False, "  ")
        self.fehler("person_not_present", self.store.answer, d, self.p["Tom"], True)
        self.store.answer(d, self.p["Ben"], False, "Oma ruft an")
        self.fehler("not_complete", self.store.revise, d, "Anders")
        self.ja(d, "Anna", "Mia")
        self.assertEqual(self.store.consent_progress(d)["objections"], [self.p["Ben"]])
        self.fehler("objections_open", self.store.close, d)
        self.fehler("proposal_title_empty", self.store.revise, d, " ")
        self.store.revise(d, "Handy weg, außer Oma ruft an")
        stand = self.store.decision(d)["consent"]
        self.assertEqual(stand["answers"], {})
        self.assertEqual(stand["log"], [{"text": "Handy weg beim Essen",
                                         "objections": [{"name": "Ben", "reason": "Oma ruft an"}]}])
        self.ja(d, "Anna", "Ben", "Mia")
        self.fehler("no_objections", self.store.revise, d, "Anders")
        self.store.close(d)
        neu = self.store.decision(self.store.new_round(d))
        self.assertEqual((neu["method"], neu["phase"], neu["consent"], neu["round"]),
                         ("consent", "collect", None, 2))
        self.assertEqual([v["title"] for v in neu["proposals"]], ["Handy weg, außer Oma ruft an", ""])
        self.assertIsNone(self.oeffnen().recovered)

    def test_genau_ein_vorschlag(self):
        d = self.anlegen(start=False)
        self.store.set_method(d, "consent")
        self.fehler("one_proposal", self.store.start_rating, d)
        self.fehler("setting_invalid", self.store.set_method, d, "x")
        self.fehler("not_collecting", self.store.set_method, self.d, "consent")

    def test_zurueck_zum_vorschlag_nimmt_den_neuen_text_mit(self):
        d = self.regel()
        self.store.answer(d, self.p["Ben"], False, "x")
        self.ja(d, "Anna", "Mia")
        self.store.revise(d, "Neu")
        self.store.stop_consent(d)
        d = self.store.decision(d)
        self.assertEqual((d["phase"], d["consent"], d["proposals"][0]["title"]), ("collect", None, "Neu"))

    def test_nach_den_steinen(self):
        kino = self.v("Kino")
        self.fehler("not_complete", self.store.start_consent, self.d, kino)
        self.fuellen({"Schwimmbad": (2, 2, 2), "Wandern": (2, 2, 2), "Kino": (0, 0, 1), "": (1, 1, 1)})
        self.fehler("not_winner", self.store.start_consent, self.d, self.v("Wandern"))
        self.store.start_consent(self.d, kino)
        self.fehler("not_collecting", self.store.set_present, self.d, self.p["Ben"], False, True)
        self.fehler("not_rating", self.store.rate, self.d, self.p["Ben"], kino, 1)
        self.store.stop_consent(self.d)
        self.assertTrue(self.store.progress(self.d)["complete"])
        self.store.start_consent(self.d, kino)
        self.ja(self.d, "Anna", "Ben", "Mia")
        self.store.close(self.d)
        self.fehler("consent_fixed", self.store.correct, self.d, {self.p["Ben"]: {kino: 2}})
        self.assertEqual(self.store.evaluate_archived(self.d)["winners"], [kino])
        self.assertIsNone(self.oeffnen().recovered)

    def test_wer_geht_nimmt_die_antwort_mit(self):
        d = self.regel()
        self.ja(d, "Ben")
        self.fehler("person_has_ratings", self.store.set_present, d, self.p["Ben"], False)
        self.store.set_present(d, self.p["Ben"], False, True)
        self.assertEqual(self.store.decision(d)["consent"]["answers"], {})
        self.store.set_present(d, self.p["Anna"], False)
        self.fehler("last_person", self.store.set_present, d, self.p["Mia"], False)

    def test_alte_dateien_werden_ergaenzt(self):
        self.fuellen(SZENARIO_1)
        self.store.close(self.d)
        self.anlegen()

        def alt(daten):
            for e in daten["decisions"] + daten["archive"]:
                del e["method"], e["consent"]
                e.pop("review", None)
        store = self.schreibe(alt)
        self.assertIsNone(store.recovered)
        self.assertEqual((store.archive()[0]["method"], store.archive()[0]["review"]), ("stones", None))

    def test_beschaedigter_konsent_faellt_auf(self):
        d = self.regel()
        self.ja(d, "Anna")
        for kaputt in (lambda c: c.update(text=""), lambda c: c["answers"].update(weg={"ok": True, "reason": ""}),
                       lambda c: c["answers"][self.p["Anna"]].update(ok=False), lambda c: c.pop("log")):
            with self.subTest():
                self.assertIsNotNone(self.schreibe(lambda x: kaputt(x["decisions"][-1]["consent"])).recovered)
                self.store._save()


class ArchivLoeschenTests(BewertungsBasis):
    def test_loeschen_loest_den_verweis_und_gibt_personen_frei(self):
        self.fuellen(SZENARIO_1)
        aid = self.store.close(self.d)
        neu = self.store.new_round(aid)
        self.store.delete_archived(aid)
        self.assertEqual(self.store.archive(), [])
        self.assertIsNone(self.store.decision(neu)["previous"])
        self.assertEqual(self.store.decision(neu)["round"], 2)
        self.fehler("decision_unknown", self.store.delete_archived, aid)
        self.store.delete_decision(neu)
        self.store.delete_profile(self.p["Ben"])
        self.assertEqual(self.oeffnen().archive(), [])
        self.assertIsNone(self.oeffnen().recovered)


class KorrekturTests(BewertungsBasis):
    def setUp(self):
        super().setUp()
        d = self.anlegen("exact", "live")
        self.fuellen(SZENARIO_2, d)
        self.ids = {t: self.v(t, d) for t in SZENARIO_2}
        self.aid = self.store.close(d)

    def test_szenario_2_protokoll_und_damalige_schwelle(self):
        self.store.update_settings(threshold=5)
        self.store.update_profile(self.p["Ben"], name="Benjamin")
        self.assertEqual(self.store.correct(
            self.aid, {self.p["Ben"]: {self.ids["Schwimmbad"]: "3", self.ids["Kino"]: "3"}}), 1)
        e = self.store.evaluate_archived(self.aid)
        self.assertEqual((e["rows"][0]["sum"], e["rows"][0]["rank"]), (4, 1))
        self.assertEqual(e["winners"], [self.ids["Schwimmbad"]])
        self.assertEqual((e["threshold"], [s["name"] for s in e["strong"]]), (8, ["Mia"]))
        (eintrag,) = self.oeffnen().archived(self.aid)["log"]
        self.assertRegex(eintrag.pop("date"), r"^\d{4}-\d\d-\d\dT")
        self.assertEqual(eintrag, {
            "person": self.p["Ben"], "name": "Ben", "proposal": self.ids["Schwimmbad"],
            "title": "Schwimmbad", "null": False, "old": 9, "new": 3})

    def test_gleicher_wert_ohne_eintrag(self):
        self.assertEqual(self.store.correct(self.aid, {self.p["Ben"]: {self.ids["Kino"]: 3}}), 0)
        self.assertEqual(self.store.archived(self.aid)["log"], [])

    def test_nur_damalige_und_gueltige_werte(self):
        kino = self.ids["Kino"]
        self.fehler("person_not_present", self.store.correct, self.aid, {self.p["Tom"]: {kino: 1}})
        self.fehler("proposal_unknown", self.store.correct, self.aid, {self.p["Ben"]: {"x": 1}})
        f = self.fehler("rating_invalid", self.store.correct, self.aid,
                        {self.p["Anna"]: {kino: 1}, self.p["Ben"]: {kino: 11}})
        self.assertEqual(f.details["fields"], [(self.p["Ben"], kino)])
        self.assertEqual(self.store.archived(self.aid)["log"], [])

    def test_weitergefuehrte_nur_lesbar(self):
        self.fuellen(SZENARIO_1)
        kino = self.v("Kino")
        self.store.new_round(self.d)
        self.fehler("round_continued", self.store.correct, self.d, {self.p["Ben"]: {kino: 1}})


class KuerzelTests(unittest.TestCase):
    def kuerzel(self, *namen):
        k = sk_engine.initials([{"id": n, "name": n} for n in namen])
        return [k[n] for n in namen]

    def test_ein_buchstabe_genuegt(self):
        self.assertEqual(self.kuerzel("anna", "Ben", "Öli"), ["A", "B", "Ö"])

    def test_gleiche_initiale_zwei_buchstaben(self):
        self.assertEqual(self.kuerzel("Mia", "Max", "Ben"), ["Mi", "Ma", "B"])

    def test_immer_eindeutig(self):
        for namen in (("Mia", "Mila", "Milan", "Mika"), ("A", "Aa", "Aaa", "aaaa"),
                      ("Al B", "Al-B", "Alb"), ("M", "Mm"), ("Anna", "Ann", "An", "A")):
            with self.subTest(namen):
                k = self.kuerzel(*namen)
                self.assertEqual(len({x.casefold() for x in k}), len(namen), k)
                self.assertTrue(all(1 <= len(x) <= 2 for x in k), k)


class DateiPruefungTests(BewertungsBasis):
    """Gültiges JSON mit unsinnigem Inhalt darf die App nicht zum Absturz bringen."""

    def test_unsinniger_inhalt_wird_gesichert(self):
        self.fuellen(SZENARIO_1)
        self.store.close(self.d)
        self.anlegen()
        with open(self.path, encoding="utf-8") as datei:
            gut = datei.read()

        def setze(*pfad_und_wert):
            *pfad, letzter, wert = pfad_und_wert

            def aendern(daten):
                for schritt in pfad:
                    daten = daten[schritt]
                daten[letzter] = wert
            return aendern

        faelle = [
            setze("settings", "threshold", 99), setze("profiles", 0, "color", "rot"),
            setze("profiles", 0, "name", ""), setze("decisions", {}),
            setze("decisions", 0, "present", ["fremd"]), setze("decisions", 0, "phase", "x"),
            setze("decisions", 0, "scale", "x"), setze("decisions", 0, "proposals", []),
            setze("decisions", 0, "question", 5), setze("decisions", 0, "ratings", {"fremd": {}}),
            setze("decisions", 0, "proposals", 0, "author", "fremd"),
            setze("decisions", 0, "round", "1"),
            setze("archive", 0, "ratings", {}), setze("archive", 0, "status", "x"),
            setze("archive", 0, "threshold", None), setze("archive", 0, "log", [{}]),
            setze("archive", 0, "closed", "gestern"),
        ]
        for nr, aendern in enumerate(faelle):
            with self.subTest(nr):
                daten = json.loads(gut)
                aendern(daten)
                with open(self.path, "w", encoding="utf-8") as datei:
                    json.dump(daten, datei)
                self.assertIsNotNone(self.oeffnen().recovered)
        with open(self.path, "w", encoding="utf-8") as datei:
            datei.write(gut)
        self.assertIsNone(self.oeffnen().recovered)


class RandfallTests(BewertungsBasis):
    """Randfälle aus der Robustheitsprüfung."""

    def test_kuerzel_auch_ohne_weitere_buchstaben(self):
        for zeichen in ("😀", "!"):
            leute = [{"id": str(n), "name": "A" * (zeichen == "!") + zeichen * n} for n in range(1, 11)]
            self.assertEqual(len(set(sk_engine.initials(leute).values())), 10)
        self.assertEqual(sk_engine.initials([{"id": "x", "name": "\u200bMia"}]), {"x": "M"})

    def test_unsichtbare_zeichen(self):
        for leer in ("\u3164", "\u2800", "\u200b \u200d"):
            self.fehler("profile_name_empty", self.store.add_profile, leer, "#D64545")
        self.fehler("profile_name_taken", self.store.add_profile, "An\u200bna", "#D64545")

    def test_datum_und_surrogat_werden_geprueft(self):
        self.fuellen(SZENARIO_1)
        self.store.close(self.d)
        with open(self.path, encoding="utf-8") as datei:
            gut = datei.read()
        for feld, wert in (("closed", "2026-12-30"), ("closed", "2026-12-30 10:00:00"), ("question", "\ud83d")):
            with open(self.path, "w", encoding="utf-8") as datei:
                datei.write(gut)
            store = self.schreibe(lambda d: d["archive"][0].update({feld: wert}))
            self.assertIsNotNone(store.recovered, wert)

    def test_bom_ist_kein_defekt(self):
        self.assertIsNone(self.schreibe(lambda d: None, "utf-8-sig").recovered)

    def test_neue_runde_ohne_verschwundene_autorin(self):
        self.fuellen(SZENARIO_1)
        aid = self.store.close(self.d)
        self.store = self.schreibe(lambda d: d["archive"][0]["proposals"][0].update(author="weg"))
        neu = self.store.new_round(aid)
        self.assertIsNone(self.store.decision(neu)["proposals"][0]["author"])
        self.assertIsNone(self.oeffnen().recovered)

    def test_kuerzel_mit_scharfem_s(self):
        namen = ("Ssb", "Sa", "ßa")
        k = sk_engine.initials([{"id": n, "name": n} for n in namen])
        self.assertEqual(len({x.casefold() for x in k.values()}), 3)

    def test_anlegen_und_erste_eingabe_gemeinsam(self):
        vorher = len(self.store.open_decisions())
        self.fehler("proposal_title_empty", self.store.create_with,
                    lambda d: self.store.add_proposal(d, ""))
        self.assertEqual(len(self.store.open_decisions()), vorher)
        with mock.patch("sk_engine.os.replace", side_effect=[OSError(28, "voll")]):
            self.fehler("save_failed", self.store.create_with, lambda d: self.store.add_proposal(d, "Kino"))
        self.assertEqual(len(self.store.open_decisions()), vorher)
        with mock.patch("sk_engine.os.replace", wraps=os.replace) as ersetzen:
            d = self.store.create_with(lambda d: self.store.add_proposal(d, "Kino"))
        self.assertEqual(ersetzen.call_count, 1, "nur ein Speichervorgang")
        self.assertEqual(self.oeffnen().decision(d)["proposals"][0]["title"], "Kino")
        self.store.set_question(d, "Wohin?")
        self.assertEqual(self.oeffnen().decision(d)["question"], "Wohin?")
