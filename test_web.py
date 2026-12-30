"""Prüft die HTML-Version: gleiche Texte und gleiche Ergebnisse wie die Python-App. Braucht Node."""
import json
import os
import random
import re
import shutil
import subprocess
import unittest

import sk_engine
from sk_engine import _evaluate, initials

SEITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs", "index.html")
NODE = shutil.which("node")
NUR_WEB = {"recovered", "no_storage", "err_save_failed", "web_note"}
NUR_APP = {"quit", "err_load_failed", "recovered", "err_save_failed"}


def teil(name):
    with open(SEITE, encoding="utf-8") as f:
        return re.search(r'<script id="%s">\n(.*?)</script>' % name, f.read(), re.S).group(1)


def node(code, daten=None):
    lauf = subprocess.run([NODE, "-e", teil("engine") + code], input=json.dumps(daten), encoding="utf-8",
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    if lauf.returncode:
        raise AssertionError(lauf.stderr)
    return json.loads(lauf.stdout)


EIN = '\nconst ein = JSON.parse(require("fs").readFileSync(0, "utf8")); const aus = x => console.log(JSON.stringify(x));\n'


class Texte(unittest.TestCase):
    def test_gleiche_texte_wie_die_app(self):
        try:
            from sk_app import TEXTE
        except ImportError:
            self.skipTest("Tkinter fehlt")
        web = json.loads(teil("texte").strip()[len("const TEXTE = "):-1])
        for sprache in ("de", "en"):
            self.assertEqual({k: v for k, v in web[sprache].items() if k not in NUR_WEB},
                             {k: v for k, v in TEXTE[sprache].items() if k not in NUR_APP})
            self.assertLessEqual(NUR_WEB, set(web[sprache]))


@unittest.skipUnless(NODE, "Node fehlt")
class Regeln(unittest.TestCase):
    def test_auswertung_wie_in_python(self):
        zufall, faelle = random.Random(7), []
        for _ in range(300):
            skala = zufall.choice(["quick", "exact"])
            leute = [{"id": "p%d" % i, "name": "N%d" % i, "color": "#2D6CDF"} for i in range(zufall.randint(1, 5))]
            ideen = [{"id": "v%d" % i, "title": "T%d" % i, "description": "", "author": None, "null": False}
                     for i in range(zufall.randint(1, 5))]
            ideen[-1].update(title="", null=True)
            voll = zufall.random() < 0.7
            werte = {p["id"]: {v["id"]: zufall.randint(0, sk_engine.SCALES[skala]) for v in ideen
                               if voll or zufall.random() < 0.6} for p in leute}
            faelle.append([{"scale": skala, "proposals": ideen}, leute, [], zufall.randint(1, 10), werte, voll])
        web = node(EIN + "aus(ein.map(f => evaluateCore(...f)));", faelle)
        for fall, ergebnis in zip(faelle, web):
            self.assertEqual(json.loads(json.dumps(_evaluate(*fall))), ergebnis)

    def test_kuerzel_wie_in_python(self):
        namen = [["Anna", "Ben"], ["Anna", "Alex", "Al"], ["Mia", "Max", "Mama"], ["Li", "Li2", "L"], ["Ö", "Öl", "o"],
                 ["A", "a1", "A 2", "Ab", "AB2"], ["Jean-Luc", "Jo", "J"], ["😀", "😀x", "ß"]]
        listen = [[{"id": str(i), "name": n} for i, n in enumerate(liste)] for liste in namen]
        self.assertEqual([initials(liste) for liste in listen], node(EIN + "aus(ein.map(initials));", listen))

    def test_texte_werden_gleich_bereinigt(self):
        texte = ["  a \n b ", "\u200b", "x\u0000y", "\u00a0", "a\u3000b", "👨\u200d👩\u200d👧", "\u3164", ""]
        self.assertEqual([sk_engine.clean_text(x) for x in texte], node(EIN + "aus(ein.map(cleanText));", texte))

    def test_ablauf(self):
        ergebnis = node(EIN + """
          const code = f => { try { f(); return null; } catch (e) { return e.code; } };
          let gespeichert = null, voll = false;
          const e = new Engine(null, d => { if (voll) throw 1; gespeichert = clone(d); }, ["Alles bleibt, wie es ist"]);
          const a = e.addProfile(" Anna ", "#2D6CDF"), b = e.addProfile("Ben", "#E8833A"), c = e.addProfile("Mia", "#2E9E5B"), r = {};
          r.doppelt = code(() => e.addProfile("anna", "#2D6CDF"));
          const d = e.createWith(id => e.setQuestion(id, "Was am Samstag?"));
          r.ohneIdee = code(() => e.startRating(d));
          r.null = code(() => e.addProposal(d, "alles bleibt, wie es ist"));
          const s = e.addProposal(d, "Schwimmbad", "", b), k = e.addProposal(d, "Kino"), n = e.decision(d).proposals[2].id;
          r.gleich = code(() => e.addProposal(d, "KINO"));
          e.startRating(d);
          r.feld = code(() => e.rateMany(d, {[a]: {[s]: "3", [k]: "1"}})); r.nichts = e.progress(d).rated;
          e.rateMany(d, {[a]: {[s]: "0", [k]: 1, [n]: "1"}, [b]: {[s]: 2, [k]: 0, [n]: 1}});
          r.zuFrueh = code(() => e.close(d)); r.geheim = e.evaluate(d).rows[0].values[a];
          r.hatWerte = code(() => e.setPresent(d, b, false));
          voll = true; r.speichern = code(() => e.rate(d, c, s, 1)); r.zurueck = e.progress(d).rated; voll = false;
          e.rateMany(d, {[c]: {[s]: 1, [k]: 0, [n]: 2}});
          r.gewinner = e.evaluate(d).winners.length === 1 && e.evaluate(d).winners[0] === k;
          e.close(d); r.benutzt = code(() => e.deleteProfile(b));
          r.geaendert = e.correct(d, {[b]: {[k]: "2"}}); r.protokoll = e.archived(d).log.length;
          const neu = e.newRound(d); r.runde = e.decision(neu).round; r.eigeneIdeen = e.decision(neu).proposals.length;
          checkData(gespeichert); r.kaputt = 0;
          for (const f of [x => { x.settings.threshold = 11; }, x => { x.decisions[0].present = ["x"]; }, x => { delete x.archive[0].ratings[a][k]; }]) {
            const x = clone(gespeichert); f(x); try { checkData(x); } catch { r.kaputt++; } }
          r.daten = clone(gespeichert); e.deleteArchived(d);
          // Alle fragen
          const q = e.createWith(id => { e.setMethod(id, "consent"); e.setQuestion(id, "Handys?"); });
          e.addProposal(q, "Weg"); const zwei = e.addProposal(q, "Zwei"); r.nurEiner = code(() => e.startRating(q)); e.deleteProposal(q, zwei);
          e.startRating(q); r.grund = code(() => e.answer(q, b, false, " ")); e.answer(q, a, true); e.answer(q, b, false, "Oma"); e.answer(q, c, true);
          r.offen = code(() => e.close(q)); e.revise(q, "Weg, außer Oma"); r.zwischen = clone(gespeichert);
          for (const p of [a, b, c]) e.answer(q, p, true);
          e.close(q, 28); r.pruefen = [e.dueReviews().length, e.dueReviews("2999-01-01").length]; checkData(gespeichert); r.konsent = clone(gespeichert);
          const q2 = e.decision(e.newRound(q)); r.weiter = [q2.method, q2.proposals[0].title, e.dueReviews("2999-01-01").length];
          const alt = clone(gespeichert); for (const x of [...alt.decisions, ...alt.archive]) if (x.method === "stones") { delete x.method; delete x.consent; delete x.review; }
          upgrade(alt); checkData(alt);
          r.geloescht = [e.archive().length, e.decision(neu).previous]; aus(r);""")
        for name in ("daten", "zwischen", "konsent"):       # das Datenformat ist dasselbe wie in der Python-App
            sk_engine._check_data(ergebnis.pop(name))
        self.assertEqual(ergebnis, {
            "doppelt": "profile_name_taken", "ohneIdee": "no_own_proposal", "null": "proposal_title_taken",
            "gleich": "proposal_title_taken", "feld": "rating_invalid", "nichts": 0, "zuFrueh": "not_complete",
            "geheim": None, "hatWerte": "person_has_ratings", "speichern": "save_failed", "zurueck": 6, "gewinner": True,
            "benutzt": "profile_in_use", "geaendert": 1, "protokoll": 1, "runde": 2, "eigeneIdeen": 3, "kaputt": 3,
            "geloescht": [1, None], "nurEiner": "one_proposal", "grund": "reason_empty", "offen": "objections_open",
            "pruefen": [0, 1], "weiter": ["consent", "Weg, außer Oma", 0]})


if __name__ == "__main__":
    unittest.main()
