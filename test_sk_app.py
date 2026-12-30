"""Tests für die Oberfläche: bedienen die echte App über echte Widget-Ereignisse.

Ohne Bildschirm oder ohne passendes Tk werden alle Tests sichtbar übersprungen.
"""
import json
import datetime
import os
import re
import string
import tempfile
import time
import traceback
import unittest
from unittest import mock

try:
    import tkinter as tk
    import sk_app
except ImportError as fehler:
    # Platzhalter, damit das Modul lädt; setUpModule überspringt dann alles sichtbar.
    OHNE_TK, tk, sk_app = str(fehler), mock.MagicMock(), mock.MagicMock()
else:
    OHNE_TK = None

App, Btn, Field, TEXTE = sk_app.App, sk_app.Btn, sk_app.Field, sk_app.TEXTE

FRAGE = "Was machen wir am Samstag?"
IDEEN = ("Schwimmbad", "Wandern", "Kino")
SZENARIO_1 = {"Anna": (0, 1, 1, 1), "Ben": (2, 1, 0, 1), "Mia": (0, 2, 1, 1)}
SZENARIO_2 = {"Anna": (0, 4, 2, 5), "Ben": (9, 3, 3, 5), "Mia": (1, 8, 4, 6)}


def setUpModule():
    if OHNE_TK:
        raise unittest.SkipTest("Tkinter ab 8.6 fehlt: " + OHNE_TK)
    try:
        fenster = tk.Tk()
        fenster.update()                # Tk 9.1 stürzt ab, wenn ein nie gezeichnetes Fenster stirbt
        fenster.destroy()
    except tk.TclError as fehler:
        raise unittest.SkipTest("Kein Bildschirm: %s" % fehler)


class Bedienung(unittest.TestCase):
    """Startet die App mit eigener Datei und bietet Klicken, Tippen und Lesen an."""

    familie = ("Anna", "Ben", "Mia", "Tom")

    def setUp(self):
        ordner = tempfile.TemporaryDirectory()
        self.addCleanup(ordner.cleanup)
        self.pfad = os.path.join(ordner.name, "data.json")
        vorher = os.environ.get("SK_FAMILY_DATA")
        os.environ["SK_FAMILY_DATA"] = self.pfad
        self.addCleanup(lambda: os.environ.pop("SK_FAMILY_DATA") if vorher is None
                        else os.environ.update(SK_FAMILY_DATA=vorher))
        self.fehler, self.klicks, self.app = [], 0, None
        self.addCleanup(self.beenden)
        self.starten()
        for i, name in enumerate(self.familie):
            self.app.store.add_profile(name, sk_app.PERSON_COLORS[i])
        self.app.show(self.app.v_home)
        self.auffrischen()

    def starten(self):
        self.app = App()
        self.app.root.report_callback_exception = (
            lambda *a: self.fehler.append("".join(traceback.format_exception(*a))))
        self.app.root.geometry("1024x700+20+40")
        self.auffrischen()

    def beenden(self):
        if self.app:
            try:
                self.app.root.destroy()
            except tk.TclError:
                pass
            self.app = None

    def tearDown(self):
        self.assertEqual(self.fehler, [], "Fehler in Tk-Callback")

    def auffrischen(self):
        self.app.root.update()
        self.assertEqual(self.fehler, [], "Fehler in Tk-Callback")

    # -- Lesen
    def widgets(self, art=tk.Widget, wurzel=None):
        gefunden, offen = [], [wurzel or self.app.overlay or self.app.root]
        while offen:
            w = offen.pop(0)
            offen[:0] = w.winfo_children()
            if isinstance(w, art) and w.winfo_ismapped():
                gefunden.append(w)
        return gefunden

    def text(self):
        """Alles, was gerade zu lesen ist, auch in Canvas-Elementen."""
        teile = []
        for w in self.widgets((tk.Label, tk.Canvas)):
            if isinstance(w, tk.Label):
                teile.append(w.cget("text"))
            else:
                teile += [w.itemcget(i, "text") for i in w.find_all() if w.type(i) == "text"]
        return "\n".join(teile).replace("\u00a0", " ")

    def pruefe_layout(self):
        """Knöpfe liegen im Fenster, ihr Text passt hinein, Klickflächen sind groß genug."""
        root = self.app.root
        for b in self.widgets(Btn):
            links = b.winfo_rootx() - root.winfo_rootx()
            self.assertGreaterEqual(links, 0, b.text)
            self.assertLessEqual(links + b.winfo_width(), root.winfo_width(), b.text)
            self.assertGreaterEqual(b.winfo_height(), 44, b.text)
            if isinstance(b, (sk_app.QuickBtn, sk_app.ExactBtn)):
                self.assertGreaterEqual(b.winfo_height(), 64)
            for i in b.find_all():
                if b.type(i) == "text":
                    x0, y0, x1, y1 = b.bbox(i)
                    self.assertTrue(x0 >= 0 and y0 >= 0 and x1 <= b.winfo_width() + 1
                                    and y1 <= b.winfo_height() + 1, "Text abgeschnitten: %r" % b.text)
        for feld in self.widgets(Field):
            self.assertGreaterEqual(feld.winfo_height(), 44)
        for b in self.widgets(Btn, self.app.footer):
            unten = b.winfo_rooty() + b.winfo_height() - root.winfo_rooty()
            self.assertLessEqual(unten, root.winfo_height(), "Knopf unter dem Rand: " + b.text)
        # Keine Beschriftung ist breiter als ihr Platz
        for label in self.widgets(tk.Label):
            self.assertLessEqual(label.winfo_reqwidth(), label.winfo_width() + 1, label.cget("text"))

    # -- Bedienen
    def knopf(self, text, nr=0):
        treffer = [b for b in self.widgets(Btn) if b.text == text]
        self.assertTrue(treffer, "Kein Knopf %r. Sichtbar: %s" % (text, [b.text for b in self.widgets(Btn)]))
        return treffer[nr]

    def druecken(self, knopf):
        """Ein echter Klick an der Stelle des Knopfs, ohne Doppelklick-Sperre zu lösen."""
        x, y = knopf.winfo_width() // 2, knopf.winfo_height() // 2
        knopf.event_generate("<ButtonPress-1>", x=x, y=y)
        knopf.event_generate("<ButtonRelease-1>", x=x, y=y)
        self.auffrischen()

    def klick(self, text, nr=0):
        Btn.last_click = (0.0, -999, -999)      # so, als wäre genug Zeit vergangen
        self.klicks += 1
        self.druecken(self.knopf(text, nr))

    def fokus(self):
        self.app.root.update()
        if self.app.root.focus_displayof() is None:
            (self.app.root.focus_lastfor() or self.app.root).focus_force()
            self.app.root.update()
        return self.app.root.focus_get() or self.app.root

    def taste(self, *namen):
        for name in namen:
            for art in ("KeyPress", "KeyRelease"):
                self.fokus().event_generate("<%s-%s>" % (art, name))
            self.app.key_up.clear()
            self.auffrischen()

    def tippen(self, text, enter=True):
        feld = self.fokus()
        self.assertIsInstance(feld, Field, "Der Fokus steht nicht in einem Eingabefeld")
        for zeichen in text:
            if zeichen == " " or zeichen.isascii() and zeichen.isalnum():
                feld.event_generate("<KeyPress-%s>" % ("space" if zeichen == " " else zeichen))
            else:                       # Umlaute und Emojis kommen auch sonst über die Eingabehilfe
                feld.insert("insert", zeichen)
        if enter:
            self.taste("Return")

    # -- Abläufe
    def entscheidung(self, ohne=("Tom",), ideen=IDEEN, genau=False, live=False):
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.tippen(FRAGE)
        for idee in ideen:
            self.tippen(idee)
        for name in ohne:
            self.klick(name)
        if genau or live:
            self.klick("Mehr Optionen ▾")
            if genau:
                self.klick("Genau: 0 bis 10")
            if live:
                self.klick("Sofort")
        self.klick("Los geht's")

    def bewerten(self, name, werte, fertig=True):
        self.klick("Ich bin " + name)
        for wert in werte:
            if self.app.store.decision(self.app.args["did"])["scale"] == "quick":
                self.klick(TEXTE["de"]["q%d" % wert])
            else:
                self.klick(str(wert))
        if fertig:
            self.klick("Fertig")

    def alle_bewerten(self, tabelle):
        for name, werte in tabelle.items():
            self.bewerten(name, werte)

    def matrix(self, result):
        return {self.app.title_of(z): (z["sum"], z["rank"]) for z in result["rows"]}


class Konsent(Bedienung):
    """Alle fragen: eigener Weg am Anfang oder Nachfrage nach den Steinen."""

    def test_vorschlag_nein_aendern_ja(self):
        self.klick("Neue Entscheidung")
        self.klick("Alle fragen")
        self.tippen("Handys am Tisch?")
        self.tippen("Handys weg beim Essen")
        self.assertFalse(self.app.idea_field.winfo_ismapped())      # einer genügt
        self.klick("Tom")
        self.klick("Los geht's")
        self.assertIn("Jetzt ist Anna dran", self.text())
        self.klick("Ja, damit kann ich leben")
        self.klick("Nein, weil …")
        self.klick("Speichern")
        self.assertIn("was dich stört", self.text())
        self.tippen("Oma ruft an")
        self.assertIn("Jetzt ist Mia dran", self.text())
        self.assertNotIn("Oma ruft an", self.text())                # bleibt geheim, bis alle gefragt sind
        self.klick("Ja, damit kann ich leben")
        self.assertIn("Ben: Oma ruft an", self.text())
        self.assertNotIn("So machen wir's", [b.text for b in self.widgets(Btn)])
        self.tippen(", außer Oma ruft an", enter=False)
        self.klick("Noch einmal fragen")
        for _ in range(3):
            self.klick("Ja, damit kann ich leben")
        self.assertIn("Alle können damit leben!", self.text())
        self.klick("In 4 Wochen")
        self.klick("So machen wir's")
        self.assertIn("Handys weg beim Essen, außer Oma ruft an", self.text())
        self.assertIn("Ihr schaut noch einmal:", self.text())
        self.assertIsNotNone(self.app.store.archive()[0]["review"])
        self.klick("Neu besprechen")
        self.assertIn("Handys weg beim Essen, außer Oma ruft an", self.text())
        self.assertEqual(self.fehler, [])

    def test_nach_den_steinen(self):
        self.entscheidung()
        self.alle_bewerten({"Anna": (2, 2, 0, 1), "Ben": (2, 2, 0, 1), "Mia": (2, 2, 1, 1)})
        self.klick("Können alle damit leben?")
        self.klick("Ja, damit kann ich leben")
        self.klick("← Zurück zum Ergebnis")
        self.klick("Ja, zurück")
        self.klick("Können alle damit leben?")
        for _ in range(3):
            self.klick("Ja, damit kann ich leben")
        self.klick("So machen wir's")
        self.assertIn("Alle können damit leben!", self.text())
        self.assertNotIn("Korrigieren", [b.text for b in self.widgets(Btn)])
        self.assertEqual(self.fehler, [])

    def test_verfahren_noch_wechseln(self):
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.tippen("Handys?")
        self.tippen("Weg damit")
        self.tippen("Alle behalten")
        self.klick("Mehr Optionen ▾")
        self.klick("Alle fragen")
        self.klick("Los geht's")
        self.assertIn("genau einen Vorschlag", self.text())
        self.klick("Löschen")
        self.klick("Los geht's")
        self.assertIn("Weg damit", self.text())
        self.assertIn("Kannst du damit leben?", self.text())
        self.assertEqual(self.fehler, [])


class ArchivLoeschen(Bedienung):
    def test_loeschen_mit_rueckfrage(self):
        app, store = self.app, self.app.store
        for i in range(21):             # zwei Seiten, auf der zweiten nur ein Eintrag
            d = store.create_decision("Frage %d" % i)
            store.add_proposal(d, "Kino")
            store.start_rating(d)
            for p in store.profiles():
                for v in store.decision(d)["proposals"]:
                    store.rate(d, p["id"], v["id"], 1)
            store.close(d)
        app.show(app.v_archive, page=1)
        self.auffrischen()
        self.klick(TEXTE["de"]["delete"])
        self.klick(TEXTE["de"]["cancel"])
        self.assertEqual(len(store.archive()), 21)
        self.klick(TEXTE["de"]["delete"])
        self.klick(TEXTE["de"]["delete"], -1)       # in der Rückfrage
        self.assertEqual(len(store.archive()), 20)
        self.assertNotIn("Frage 0", [a["question"] for a in store.archive()])
        self.assertEqual(len([b for b in self.widgets(Btn) if b.text == TEXTE["de"]["show"]]), 20)
        self.assertEqual(self.fehler, [])


class TextTests(unittest.TestCase):
    def test_gleiche_schluessel_und_platzhalter(self):
        de, en = TEXTE["de"], TEXTE["en"]
        self.assertEqual(set(de), set(en))

        def felder(text):
            return {f for _, f, _, _ in string.Formatter().parse(text) if f}
        for key in de:
            self.assertTrue(de[key].strip() and en[key].strip(), key)
            self.assertEqual(felder(de[key]), felder(en[key]), key)

    def test_jeder_engine_code_ist_uebersetzt(self):
        ordner = os.path.dirname(os.path.abspath(sk_app.__file__))
        with open(os.path.join(ordner, "sk_engine.py"), encoding="utf-8") as datei:
            codes = set(re.findall(r'SKError\("(\w+)"', datei.read()))
        self.assertGreater(len(codes), 20)
        self.assertEqual({c for c in codes if "err_" + c not in TEXTE["de"]}, set())

    def test_kontraste(self):
        for flaeche in (sk_app.BG, sk_app.CARD, "#F7F0E0", "#F4EDDD"):
            self.assertGreaterEqual(sk_app.contrast(sk_app.MUTED, flaeche), 4.5, flaeche)
        for flaeche, _, schrift, _ in Btn.KINDS.values():
            self.assertGreaterEqual(sk_app.contrast(schrift, flaeche), 4.5, (schrift, flaeche))
        self.assertEqual(sk_app.ink_on(sk_app.YELLOW), sk_app.INK)
        self.assertEqual(sk_app.ink_on(sk_app.ORANGE), sk_app.INK)


class AnsichtenTests(Bedienung):
    def ansichten(self):
        """Baut Daten auf und liefert (Name, Funktion) für jede Ansicht."""
        app, store = self.app, self.app.store
        p = {x["name"]: x["id"] for x in store.profiles()}

        def neu(scale, visibility, werte=None, start=True):
            d = store.create_decision(FRAGE)
            store.set_scale(d, scale)
            store.set_visibility(d, visibility)
            for idee in IDEEN:
                store.add_proposal(d, idee, "Mit allen zusammen", p["Tom"])
            store.set_present(d, p["Tom"], False)
            if start:
                store.start_rating(d)
            ids = [v["id"] for v in store.decision(d)["proposals"]]
            for name, zahlen in (werte or {}).items():
                for vid, zahl in zip(ids, zahlen):
                    store.rate(d, p[name], vid, zahl)
            return d, ids
        sammeln, _ = neu("quick", "hidden", start=False)
        schnell, sids = neu("quick", "hidden", {"Anna": SZENARIO_1["Anna"]})
        genau, gids = neu("exact", "live", {"Anna": SZENARIO_2["Anna"], "Ben": (3,)})
        fertig1, _ = neu("quick", "hidden", SZENARIO_1)
        fertig2, _ = neu("exact", "live", SZENARIO_2)
        archiv, aids = neu("exact", "live", SZENARIO_2)
        store.close(archiv)
        store.correct(archiv, {p["Ben"]: {aids[0]: 3}})
        weiter, _ = neu("quick", "hidden", SZENARIO_1)
        runde2 = store.new_round(weiter)

        def konsent(*antworten, start=True):
            d = store.create_decision(FRAGE)
            store.set_method(d, "consent")
            store.add_proposal(d, "Beim Essen liegen alle Handys in der Küche, auch die der Eltern und der Gäste",
                               "Außer jemand wartet auf einen wichtigen Anruf")
            if start:
                store.start_rating(d)
            for pid, grund in zip(p.values(), antworten):
                store.answer(d, pid, not grund, grund)
            return d
        vorschlag, fragen, ja = konsent(start=False), konsent(""), konsent("", "", "", "")
        nein = konsent("", "Oma ruft immer beim Essen an", "Das finde ich ungerecht", "")
        abgemacht = konsent("", "Oma ruft an", "", "")
        store.revise(abgemacht, "Handys weg, außer Oma ruft an")
        for pid in p.values():
            store.answer(abgemacht, pid, True)
        store.close(abgemacht, review_days=28)
        with mock.patch("sk_engine.datetime") as uhr:       # vor langer Zeit abgemacht: Prüfen ist fällig
            uhr.date.today.return_value = datetime.date(2020, 1, 1)
            uhr.timedelta, uhr.datetime = datetime.timedelta, datetime.datetime
            store.close(konsent("", "", "", ""), review_days=7)
        nur_null, _ = neu("quick", "hidden", {n: (2, 1, 1, 0) for n in ("Anna", "Ben", "Mia")})
        return [
            ("home", lambda: app.show(app.v_home)),
            ("collect_leer", lambda: app.show(app.v_collect)),
            ("collect", lambda: app.show(app.v_collect, did=sammeln)),
            ("collect_runde2", lambda: app.show(app.v_collect, did=runde2)),
            ("collect_optionen", lambda: (app.show(app.v_collect, did=sammeln),
                                          app.z.update(options=True), app.refresh())),
            ("collect_aendern", lambda: (app.show(app.v_collect, did=sammeln),
                                         app.edit_idea(store.decision(sammeln)["proposals"][0]))),
            ("hub", lambda: app.show(app.v_hub, did=schnell)),
            ("hub_live", lambda: app.show(app.v_hub, did=genau)),
            ("hub_fertig", lambda: app.show(app.v_hub, did=fertig1)),
            ("rate_schnell", lambda: app.show(app.v_rate, did=schnell, pid=p["Mia"], vid=sids[0])),
            ("rate_genau", lambda: app.show(app.v_rate, did=genau, pid=p["Mia"], vid=gids[3])),
            ("rate_nochmal", lambda: app.show(app.v_rate, did=schnell, pid=p["Anna"], vid=sids[1])),
            ("review", lambda: app.show(app.v_review, did=schnell, pid=p["Anna"])),
            ("people", lambda: app.show(app.v_people, did=schnell)),
            ("table", lambda: app.show(app.v_table, did=genau)),
            ("result_schnell", lambda: app.show(app.v_result, did=fertig1)),
            ("result_genau", lambda: (app.show(app.v_result, did=fertig2),
                                      app.z.update(matrix=True), app.refresh())),
            ("result_null", lambda: app.show(app.v_result, did=nur_null)),
            ("method", lambda: app.show(app.v_method)),
            ("collect_konsent", lambda: (app.show(app.v_collect, did=vorschlag),
                                         app.z.update(options=True), app.refresh())),
            ("consent", lambda: app.show(app.v_consent, did=fragen)),
            ("consent_nein", lambda: (app.show(app.v_consent, did=fragen), app.z.update(no=True), app.refresh())),
            ("consent_fertig", lambda: app.show(app.v_consent, did=nein)),
            ("agreed_nein", lambda: app.show(app.v_agreed, did=nein)),
            ("agreed", lambda: app.show(app.v_agreed, did=ja)),
            ("archived_konsent", lambda: app.show(app.v_archived, aid=abgemacht)),
            ("archive", lambda: app.show(app.v_archive)),
            ("archived", lambda: app.show(app.v_archived, aid=archiv)),
            ("archived_weiter", lambda: app.show(app.v_archived, aid=weiter, origin=runde2)),
            ("correct", lambda: app.show(app.v_correct, aid=archiv)),
            ("family", lambda: app.show(app.v_family)),
            ("settings", lambda: app.show(app.v_settings)),
            ("ask", lambda: (app.show(app.v_home), app.ask("Wirklich?", "Ja", lambda: None))),
            ("fatal", lambda: app.show(app.v_fatal, error=sk_app.SKError("load_failed", path="/x"))),
        ]

    def test_jede_ansicht_in_beiden_sprachen(self):
        ansichten = self.ansichten()
        for sprache in ("de", "en"):
            self.app.lang = sprache
            for groesse in ("1024x700", "1440x900"):
                self.app.root.geometry(groesse)
                for name, oeffnen in ansichten:
                    with self.subTest(name, sprache=sprache, groesse=groesse):
                        oeffnen()
                        self.auffrischen()
                        self.pruefe_layout()

    def test_sprache_wechseln_behaelt_eingaben(self):
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.tippen(FRAGE)
        self.tippen("Halb fer", enter=False)
        self.klick("EN")
        self.assertIn("What is it about?", self.text())
        self.assertIn(TEXTE["en"]["null"], self.text())
        self.assertEqual(self.app.question_field.get(), FRAGE)
        self.assertEqual(self.app.idea_field.get(), "Halb fer")

    def test_zehn_personen_zehn_ideen(self):
        for i in range(6):
            self.app.store.add_profile("Mitglied Nummer %d" % i, sk_app.PERSON_COLORS[4 + i])
        lang = "Donaudampfschifffahrtsgesellschaftskapitänsmützenabzeichen Ausflug %d mit allen 🍕"
        d = self.app.store.create_decision("W" * 140)
        for i in range(10):
            self.app.store.add_proposal(d, (lang % i)[:80], "x " * 140)
        self.app.show(self.app.v_collect, did=d)
        self.auffrischen()
        self.pruefe_layout()
        self.assertIn(TEXTE["de"]["ideas_many"], self.text())
        self.klick("Los geht's")
        self.pruefe_layout()
        ids = [v["id"] for v in self.app.store.decision(d)["proposals"]]
        self.app.store.rate_many(d, {p["id"]: {v: 2 for v in ids} for p in self.app.store.profiles()})
        for ansicht in (self.app.v_result, self.app.v_table, self.app.v_people, self.app.v_hub):
            self.app.show(ansicht, did=d)
            self.auffrischen()
            self.pruefe_layout()


class SzenarioTests(Bedienung):
    def test_1_schnell_verdeckt(self):
        self.entscheidung()
        did = self.app.args["did"]
        self.assertIn("Jetzt ist Anna dran", self.text())
        self.bewerten("Anna", SZENARIO_1["Anna"])
        self.assertIn("Jetzt ist Ben dran", self.text())
        self.assertNotIn("So steht es gerade", self.text())
        self.bewerten("Ben", SZENARIO_1["Ben"])
        self.assertEqual({w for z in self.app.store.evaluate(did)["rows"] for w in z["values"].values()},
                         {None})
        self.bewerten("Mia", SZENARIO_1["Mia"])
        text = self.text()
        self.assertIn("Gleich gut! Besprecht am Tisch, was ihr nehmt.", text)
        self.assertIn("Der kleinste Haufen gewinnt.", text)
        self.assertIn("Ben möchte Schwimmbad gar nicht. Was müsste anders sein, damit es für Ben okay ist?",
                      text)
        self.assertIn("Mia möchte Wandern gar nicht.", text)
        self.assertEqual(text.count("möchte"), 2)
        self.assertNotIn("nicht abgestimmt", text)
        self.klick("Alle Bewertungen ▾")
        self.assertIn("Tom\nnicht abgestimmt", self.text())
        self.assertEqual(self.matrix(self.app.store.evaluate(did)), {
            "Schwimmbad": (2, 1), "Wandern": (4, 4), "Kino": (2, 1), TEXTE["de"]["null"]: (3, 3)})
        self.klick("So machen wir's")
        self.assertEqual(self.app.store.open_decisions(), [])
        self.klick("Archiv")
        self.assertIn("Ergebnis: Schwimmbad / Kino", self.text())

    def test_2_genau_live_korrektur(self):
        self.entscheidung(genau=True, live=True)
        did = self.app.args["did"]
        self.bewerten("Anna", SZENARIO_2["Anna"])
        self.assertIn("So steht es gerade", self.text())
        self.bewerten("Ben", SZENARIO_2["Ben"])
        self.bewerten("Mia", SZENARIO_2["Mia"])
        self.assertIn("Kino stört uns am wenigsten.", self.text())
        self.assertIn("Ben möchte Schwimmbad gar nicht.", self.text())
        self.assertIn("Mia möchte Wandern gar nicht.", self.text())
        self.assertEqual(self.matrix(self.app.store.evaluate(did)), {
            "Schwimmbad": (10, 2), "Wandern": (15, 3), "Kino": (9, 1), TEXTE["de"]["null"]: (16, 4)})
        self.klick("So machen wir's")
        self.klick("Einstellungen")
        self.klick("5")
        self.assertEqual(self.app.store.settings()["threshold"], 5)
        self.klick("Archiv")
        self.klick("Ansehen")
        self.klick("Korrigieren")
        self.taste("Tab")                       # Anna → Ben, Zeile Schwimmbad
        feld = self.fokus()
        self.assertEqual(feld.get(), "9")
        feld.delete(0, "end")
        feld.insert(0, "3")
        self.klick("Speichern")
        text = self.text()
        self.assertIn("Schwimmbad stört uns am wenigsten.", text)
        self.assertIn("Ben bei Schwimmbad: 9 → 3", text)
        self.assertIn("Ab der Zahl 8 fragt ihr nach.", text)
        self.assertNotIn("Ben möchte", text)

    def test_3_unterbrechung(self):
        self.entscheidung()
        self.klick("Mia")
        self.bewerten("Mia", (0, 1), fertig=False)
        self.app.quit()
        self.starten()
        self.assertIn("2 von 12 bewertet", self.text())
        self.klick("Weiter")
        self.klick("Wer ist dabei?")
        self.klick("Mia")
        self.assertIn("Mia ist doch nicht dabei. Die Bewertungen von Mia werden gelöscht.", self.text())
        self.klick("Abbrechen")
        self.assertEqual(self.app.store.progress(self.app.args["did"])["rated"], 2)
        self.klick("Mia")
        self.klick("Ja, löschen")
        self.klick("Weiter", -1)
        self.bewerten("Anna", (0, 1, 1, 1))
        self.bewerten("Ben", (0, 1, 1, 1))
        self.assertIn("Schwimmbad stört uns am wenigsten.", self.text())
        self.klick("So machen wir's")
        (eintrag,) = self.app.store.archive()
        self.assertEqual([p["name"] for p in eintrag["people"]], ["Anna", "Ben"])

    def test_4_neue_runde(self):
        self.entscheidung()
        self.alle_bewerten(SZENARIO_1)
        self.klick("Vorschläge verbessern")
        self.assertIn("Runde 2", self.text())
        titel = [w.cget("text") for w in self.widgets(tk.Label) if w.cget("text") in IDEEN]
        self.klick("Ändern", titel.index("Schwimmbad"))
        self.tippen(", nur eine Stunde")
        self.assertIn("Schwimmbad, nur eine Stunde", self.text())
        self.klick("Los geht's")
        self.alle_bewerten({n: (0, 2, 1, 1) for n in ("Anna", "Ben", "Mia")})
        self.assertIn("Schwimmbad, nur eine Stunde stört uns am wenigsten.", self.text())
        self.klick("So machen wir's")
        neu, alt = self.app.store.archive()
        self.assertEqual((neu["status"], neu["previous"], alt["status"]), ("done", alt["id"], "continued"))
        self.klick("Vorige Runde ansehen")
        self.assertIn("Diese Runde habt ihr weitergeführt.", self.text())
        self.assertNotIn("gewinnt", self.text())
        self.assertNotIn("Korrigieren", [b.text for b in self.widgets(Btn)])

    def test_5_hoechstens_zwanzig_klicks(self):
        self.klicks = 0
        self.entscheidung(ideen=("Kino", "Wandern"))
        self.alle_bewerten({n: (0, 1, 2) for n in ("Anna", "Ben", "Mia")})
        self.assertIn("Kino stört uns am wenigsten.", self.text())
        print("\nKlicks bis zum Ergebnis: %d" % self.klicks)
        self.assertLessEqual(self.klicks, 20)


class VerhaltenTests(Bedienung):
    def test_erster_start_fuehrt_zu_profilen(self):
        self.beenden()
        os.unlink(self.pfad)
        self.starten()
        self.assertIn("Wer gehört zu eurer Familie?", self.text())
        self.tippen("Anna")
        self.tippen("anna")
        self.assertIn("Den Namen anna gibt es schon.", self.text())
        self.fokus().delete(0, "end")
        self.tippen("Ben")
        self.klick("Weiter")
        self.knopf("Neue Entscheidung")
        self.assertEqual(len({p["color"] for p in self.app.store.profiles()}), 2)

    def test_beschaedigte_datei_zeigt_hinweis(self):
        self.beenden()
        with open(self.pfad, "w") as datei:
            datei.write("{kaputt")
        self.starten()
        self.assertIn("data.json.defekt-", self.text())

    def test_doppelklick_loest_nur_einmal_aus(self):
        self.entscheidung()
        knopf = self.knopf("Ich bin Anna")
        x, y = knopf.winfo_rootx() + 260, knopf.winfo_rooty() + 40
        Btn.last_click = (0.0, -999, -999)

        def klick_am_ort():
            ziel = self.app.root.winfo_containing(x, y)
            if ziel is None:
                self.skipTest("Fenster ist verdeckt")
            for art in ("ButtonPress", "ButtonRelease"):
                ziel.event_generate("<%s-1>" % art, x=x - ziel.winfo_rootx(), y=y - ziel.winfo_rooty())
            self.auffrischen()
        klick_am_ort()
        self.assertIn("Idee 1 von 4", self.text())
        did = self.app.args["did"]
        mitte = self.knopf("Stört mich etwas")
        x, y = mitte.winfo_rootx() + 100, mitte.winfo_rooty() + 90
        klick_am_ort()
        klick_am_ort()
        self.assertEqual(self.app.store.progress(did)["rated"], 1, "Doppelklick bewertet nur eine Idee")
        time.sleep(Btn.DOUBLE + 0.05)
        klick_am_ort()
        self.assertEqual(self.app.store.progress(did)["rated"], 2)

    def test_tasten_schnell(self):
        self.entscheidung()
        self.klick("Ich bin Anna")
        self.taste("0", "7", "2", "1", "1")
        self.assertIn("Anna, stimmt das so?", self.text())
        did, pid = self.app.args["did"], self.app.args["pid"]
        self.assertEqual(list(self.app.store.own_ratings(did, pid).values()), [0, 2, 1, 1])

    def test_gehaltene_taste_bewertet_nur_einmal(self):
        self.entscheidung()
        self.klick("Ich bin Anna")
        for _ in range(5):
            self.fokus().event_generate("<KeyPress-2>")
            self.auffrischen()
        self.assertEqual(self.app.store.progress(self.app.args["did"])["rated"], 1)

    def test_tasten_genau(self):
        self.entscheidung(genau=True)
        self.klick("Ich bin Anna")
        did, pid = self.app.args["did"], self.app.args["pid"]
        self.taste("Return")
        self.assertEqual(self.app.store.own_ratings(did, pid), {}, "kein Wert ist vorausgewählt")
        for folge in (("1", "0"), ("1", "5"), ("4", "0"), ("1",)):
            self.taste(*folge)
            self.taste("Return")
        self.assertEqual(list(self.app.store.own_ratings(did, pid).values()), [10, 5, 0, 1])

    def test_zurueck_und_aendern(self):
        self.entscheidung()
        self.klick("Ich bin Anna")
        self.klick("Stört mich etwas")
        self.klick("← Zurück")
        self.assertIn("Idee 1 von 4", self.text())
        self.assertIn("Bisher gewählt: 1", self.text())
        self.klick("Will ich gar nicht")
        self.taste("0", "0", "0")
        self.klick("Ändern", 3)
        self.assertIn("Idee 4 von 4", self.text())
        self.klick("Stört mich etwas")
        self.assertIn("Anna, stimmt das so?", self.text())
        werte = self.app.store.own_ratings(self.app.args["did"], self.app.args["pid"])
        self.assertEqual(list(werte.values()), [2, 0, 0, 1])

    def test_alle_eingeben(self):
        self.entscheidung()
        self.klick("Alle eingeben")
        self.assertIn("auch die geheimen", self.text())
        self.klick("Ja, zeigen")
        for wert in ("0", "2", "0", "1", "1", "2", "1", "0", "9", "1", "1"):
            self.fokus().insert(0, wert)
            self.taste("Tab")
        self.fokus().insert(0, "x")
        self.klick("Speichern")
        did = self.app.args["did"]
        self.assertEqual(self.app.store.progress(did)["rated"], 0)
        self.assertIn("Mia bei Kino, Mia bei Alles bleibt", self.text())
        self.fokus().delete(0, "end")
        self.fokus().insert(0, "1")
        self.klick("Archiv")
        self.assertIn("noch nicht gespeichert", self.text())
        self.klick("Abbrechen")
        self.taste("Tab", "Tab", "Tab")
        self.fokus().delete(0, "end")
        self.klick("Speichern")
        self.assertEqual(self.app.store.progress(did)["rated"], 11, "leeres Feld ändert nichts")
        self.klick("Ich bin Mia")
        self.klick("Stört mich etwas")
        self.klick("Fertig")
        self.assertIn("Gleich gut!", self.text())

    def test_fehlermeldungen_beim_sammeln(self):
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.klick("Los geht's")
        self.assertIn("Schreibt zuerst auf, worum es geht.", self.text())
        self.assertEqual(self.app.store.open_decisions(), [], "Leere Entscheidungen entstehen nicht")
        self.tippen(FRAGE)
        self.klick("Los geht's")
        self.assertIn("Schreibt mindestens eine Idee auf.", self.text())
        self.tippen("Kino")
        self.tippen(" KINO ")
        self.assertIn("„KINO“ steht schon da.", self.text())
        self.fokus().delete(0, "end")
        self.tippen("Wandern", enter=False)
        self.klick("Los geht's")
        titel = [v["title"] for v in self.app.store.decision(self.app.args["did"])["proposals"]]
        self.assertEqual(titel, ["Kino", "Wandern", ""], "Getippte Idee geht beim Start nicht verloren")

    def test_zu_langer_text_wird_begrenzt(self):
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.tippen("ä" * 5000)
        self.assertEqual(len(self.app.question_field.get()), sk_app.MAX_QUESTION)

    def test_loeschen_mit_rueckfrage(self):
        self.entscheidung()
        self.klick("Entscheidungen")
        self.klick("Löschen")
        self.taste("Escape")
        self.assertEqual(len(self.app.store.open_decisions()), 1)
        self.klick("Löschen")
        self.klick("Löschen")
        self.assertEqual(self.app.store.open_decisions(), [])

    def test_familie_bearbeiten(self):
        self.entscheidung()
        self.klick("Familie")
        self.klick("Löschen", 1)
        self.klick("Löschen")
        self.assertIn("Ben kommt in einer Entscheidung vor", self.text())
        self.klick("Löschen", 3)
        self.klick("Löschen")
        self.assertEqual(len(self.app.store.profiles()), 3)
        self.klick("Ändern", 0)
        self.tippen("bell")
        self.assertEqual(self.app.store.profiles()[0]["name"], "Annabell")

    def test_mausrad_rollt(self):
        for i in range(8):
            self.app.store.create_decision("Frage %d" % i)
        self.app.show(self.app.v_home)
        self.auffrischen()
        leinwand = self.app.scroll.canvas
        for _ in range(5):
            self.app.page.event_generate("<MouseWheel>", delta=-120)
        self.auffrischen()
        self.assertGreater(leinwand.yview()[0], 0)
        for _ in range(9):
            self.app.page.event_generate("<MouseWheel>", delta=1)
        self.auffrischen()
        self.assertEqual(leinwand.yview()[0], 0)

    def test_gespeicherte_datei_ist_lesbar(self):
        self.entscheidung()
        with open(self.pfad, encoding="utf-8") as datei:
            self.assertEqual(json.load(datei)["decisions"][0]["question"], FRAGE)


class PrueferTests(Bedienung):
    """Mängel aus der Prüfung, jeweils zuerst hier nachgestellt."""

    def grosse_familie(self, namen=None):
        for i, name in enumerate(namen or ["Andreas%d" % n for n in range(6)]):
            self.app.store.add_profile(name, sk_app.PERSON_COLORS[4 + i])
        return self.app.store.profiles()

    def ergebnis(self, werte, ideen=IDEEN):
        store = self.app.store
        d = store.create_decision(FRAGE)
        store.set_scale(d, "exact")
        for idee in ideen:
            store.add_proposal(d, idee)
        store.start_rating(d)
        for person, wert in zip(store.profiles(), werte):
            store.rate_many(d, {person["id"]: {v["id"]: wert for v in store.decision(d)["proposals"]}})
        self.app.show(self.app.v_result, did=d)
        self.auffrischen()
        return d

    def test_balken_zeigen_jeden_wert_als_text(self):
        leute = self.grosse_familie()
        self.ergebnis([1, 1, 1, 10, 9, 2, 1, 1, 3, 10])
        kuerzel = sk_app.initials(leute)
        for person, wert in zip(leute, [1, 1, 1, 10, 9, 2, 1, 1, 3, 10]):
            self.assertIn("%s %d" % (kuerzel[person["id"]], wert), self.text())
        self.pruefe_layout()

    def test_matrix_titel_passt_in_die_spalte(self):
        self.grosse_familie(["Maximiliane Nr %d" % n for n in range(6)])
        self.ergebnis([5] * 10, ["Donaudampfschifffahrtsgesellschaftskapitaensmuetzenabzeichenverleihungsfeier"])
        self.app.root.geometry("1024x700")
        self.klick("Alle Bewertungen ▾")
        rahmen = self.app.matrix_box
        for label in self.widgets(sk_app.Txt, rahmen):
            self.assertLessEqual(label.winfo_reqwidth(), label.winfo_width() + 1, label.cget("text"))
            self.assertGreaterEqual(label.winfo_rootx(), rahmen.winfo_rootx())

    def test_name_mit_acht_buchstaben_steht_ganz_da(self):
        self.app.store.add_profile("Annabell", sk_app.PERSON_COLORS[5])
        self.app.store.add_profile("Theodora", sk_app.PERSON_COLORS[6])
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.assertIn("Annabell", self.text())
        self.assertIn("Theodora", self.text())
        self.pruefe_layout()

    def test_volle_familie_zeigt_hinweis_statt_formular(self):
        self.grosse_familie()
        self.klick("Familie")
        self.assertIn("Mehr als 10 Personen gehen nicht.", self.text())
        self.assertNotIn("Hinzufügen", [b.text for b in self.widgets(Btn)])
        self.klick("Ändern", 0)
        self.tippen("bell")
        self.assertEqual(self.app.store.profiles()[0]["name"], "Annabell")

    def test_angefangene_person_ist_zuerst_dran(self):
        self.entscheidung()
        self.klick("Mia")
        self.bewerten("Mia", (0, 1), fertig=False)
        self.klick("Entscheidungen")
        self.klick("Weiter")
        self.assertIn("Jetzt ist Mia dran", self.text())

    def test_hinweis_erst_ab_sechs_eigenen_ideen(self):
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.tippen(FRAGE)
        for i in range(5):
            self.tippen("Idee %d" % i)
        self.assertNotIn(TEXTE["de"]["ideas_many"], self.text())
        self.tippen("Idee 6")
        self.assertIn(TEXTE["de"]["ideas_many"], self.text())
        self.app.scroll.canvas.yview_moveto(1)
        self.auffrischen()
        kopf = [w.cget("text") for w in self.widgets(tk.Label, self.app.header)]
        self.assertTrue(any("Schreibt nur Ideen auf, die wirklich gehen." in t for t in kopf),
                        "steht dauerhaft da, auch beim Rollen")

    def test_null_loesung_gewinnt_allein(self):
        self.entscheidung()
        self.alle_bewerten({n: (1, 1, 1, 0) for n in ("Anna", "Ben", "Mia")})
        self.assertIn("Es bleibt, wie es ist. Vielleicht findet ihr noch eine bessere Idee?", self.text())
        self.assertNotIn("stört uns am wenigsten", self.text())

    def test_ungueltiges_feld_ist_markiert(self):
        self.entscheidung(live=True)
        self.klick("Alle eingeben")
        felder = list(self.app.cells.values())
        felder[1].insert(0, "7")
        self.klick("Speichern")
        self.assertNotEqual(felder[1].cget("bg"), felder[0].cget("bg"))
        self.assertIs(self.fokus(), felder[1])


class RobustheitTests(Bedienung):
    """Mängel aus der Robustheitsprüfung."""

    def titel(self, nr=0):
        return [v["title"] for v in self.app.store.open_decisions()[nr]["proposals"]]

    def test_gekuerzter_text_wird_auch_gespeichert(self):
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.fokus().insert(0, "f" * 500)
        self.taste("Return")
        self.fokus().insert(0, "i" * 200)
        self.taste("Return")
        self.assertEqual(self.app.store.open_decisions()[0]["question"], "f" * 140)
        self.assertEqual(self.titel(), ["i" * 80, ""])

    def test_abgelehnte_idee_legt_keine_entscheidung_an(self):
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.klick("Hinzufügen")
        self.fokus().insert(0, TEXTE["de"]["null"])
        self.klick("Hinzufügen")
        self.assertIn("steht schon da", self.text())
        self.assertEqual(self.app.store.open_decisions(), [])
        self.fokus().delete(0, "end")
        self.app.question_field.insert(0, "\u200b")
        self.klick("Entscheidungen")
        self.assertEqual(self.app.store.open_decisions(), [])

    def test_halbe_idee_bleibt_beim_wechsel_erhalten(self):
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.tippen(FRAGE)
        self.tippen("Halbe Idee", enter=False)
        self.klick("Archiv")
        self.assertEqual(self.titel(), ["Halbe Idee", ""])

    def test_bearbeiten_bleibt_beim_wechsel_zur_naechsten_idee(self):
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.tippen(FRAGE)
        for idee in ("Kino", "Wandern"):
            self.tippen(idee)
        self.klick("Ändern", 0)
        self.tippen("tag", enter=False)
        self.klick("Ändern", 0)
        self.assertEqual(self.titel(), ["Kino", "Wanderntag", ""])

    def test_speicherfehler_beim_verlassen_wird_gemeldet(self):
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.tippen(FRAGE, enter=False)
        with mock.patch("sk_engine.os.replace", side_effect=OSError(28, "voll")):
            self.klick("Archiv")
            self.assertIn("Speichern ging nicht.", self.text())
            self.klick("Abbrechen")
            self.assertEqual(self.app.question_field.get(), FRAGE)
            self.app.quit()
            self.auffrischen()
            self.assertIn("Speichern ging nicht.", self.text())
            self.klick("Abbrechen")
        self.klick("Archiv")
        self.assertEqual(self.app.store.open_decisions()[0]["question"], FRAGE)

    def test_archiv_blaettert(self):
        store = self.app.store
        leute = [p["id"] for p in store.profiles()]
        for i in range(45):
            d = store.create_decision("Frage %d" % i)
            store.add_proposal(d, "Kino")
            store.start_rating(d)
            store.rate_many(d, {p: {v["id"]: 1 for v in store.decision(d)["proposals"]} for p in leute})
            store.close(d)
        self.klick("Archiv")
        self.assertIn("Frage 44", self.text())
        self.klick("Ältere zeigen")
        self.klick("Ältere zeigen")
        self.assertIn("Frage 0", self.text())
        self.assertNotIn("Ältere zeigen", self.text())
        self.klick("Ansehen")
        self.klick("← Zurück")
        self.assertIn("Frage 0", self.text())
        self.klick("Neuere zeigen")
        self.assertIn("Frage 24", self.text())

    def test_lange_gehaltene_taste(self):
        self.entscheidung()
        self.klick("Ich bin Anna")
        for _ in range(3):
            self.fokus().event_generate("<KeyPress-1>")
            self.auffrischen()
            time.sleep(1)
        self.assertEqual(self.app.store.progress(self.app.args["did"])["rated"], 1)

    def test_jeder_fehlercode_laesst_sich_anzeigen(self):
        self.app.error_text(sk_app.SKError("setting_invalid", key="x"))

    def test_halber_name_und_halbe_beschreibung_fragen_nach(self):
        self.klick("Familie")
        self.tippen("Lena", enter=False)
        self.klick("Archiv")
        self.assertIn("noch nicht gespeichert", self.text())
        self.klick("Abbrechen")
        self.assertEqual(self.app.name_field.get(), "Lena")
        self.klick("Weiter")
        self.klick("Ja, verwerfen")
        self.klick("Neue Entscheidung")
        self.klick("Steine legen")
        self.klick("Mehr Optionen ▾")
        self.app.z["desc"] = "Nur Beschreibung"
        self.klick("Archiv")
        self.assertIn("noch nicht gespeichert", self.text())
        self.klick("Ja, verwerfen")
        self.klick("Familie")
        self.klick("Ändern", 0)
        self.klick("Archiv")
        self.assertIsNone(self.app.overlay, "Ohne Änderung keine Rückfrage")

    def test_entfernen_bei_zwei_anwesenden_fragt_nach(self):
        self.entscheidung(ohne=("Tom", "Mia"))
        self.bewerten("Anna", (0, 1, 1, 1))
        self.klick("Wer ist dabei?")
        self.klick("Anna")
        self.assertIn("Die Bewertungen von Anna werden gelöscht.", self.text())
        self.klick("Ja, löschen")
        self.klick("Ben")
        self.assertIn("Eine Person muss dabei bleiben.", self.text())
