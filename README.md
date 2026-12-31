# SK-Familie

Eine kleine Desktop-App, mit der eine Familie am Tisch schnell entscheidet. Gefragt wird nicht
„Was gefällt dir am besten?“, sondern „Wie sehr stört dich das?“. Die Idee, die alle zusammen am
wenigsten stört, gewinnt. Kein Netz, kein Konto, nur die Python-Standardbibliothek.

![So geht's: Alle legen Steine, der kleinste Haufen gewinnt](animation/so-gehts-de.gif)

*[In English](animation/so-gehts-en.gif) · die App selbst gibt es auf Deutsch und Englisch.*

| Bewerten | Ergebnis |
|---|---|
| ![Bewerten](screenshots/bewertung.png) | ![Ergebnis](screenshots/ergebnis.png) |

## Im Browser, ohne Installation

**[braegel.github.io/sk-familie](https://braegel.github.io/sk-familie/)** läuft auf Computer, Tablet und Handy.
Es ist eine einzige Datei, [docs/index.html](docs/index.html): Man kann sie auch herunterladen und ohne Internet öffnen.

Alles bleibt in dem Browser, in dem ihr es eingebt; die Seite sendet nichts. Wer die Browserdaten löscht, löscht
auch die Entscheidungen. Safari räumt sie von selbst weg, wenn man die Seite etwa eine Woche lang nicht benutzt.
Browser und Programm haben getrennte Daten.

## Fertige Programme

Unter [Releases](../../releases/latest) herunterladen. Python ist dafür nicht nötig.

Zurzeit gibt es die Version für Macs mit Apple-Chip. Die anderen folgen; bis dahin läuft die App dort
[mit Python](#start-mit-python).

| System | Datei | So startet es |
|---|---|---|
| macOS, M1 und neuer | `SK-Familie-macOS-AppleSilicon.zip` | entpacken, `SK-Familie` in „Programme“ ziehen, öffnen |
| macOS, Intel | `SK-Familie-macOS-Intel.zip` | wie oben |
| Windows | `SK-Familie-Windows.exe` | doppelklicken |
| Linux (x86_64) | `SK-Familie-Linux-x86_64.tar.gz` | entpacken, `./SK-Familie` |

**Warnung beim ersten Start:** Die Programme sind nicht kostenpflichtig signiert, deshalb fragt das
System nach.

- **macOS:** Einmal öffnen und die Meldung schließen. Dann unter *Systemeinstellungen → Datenschutz &
  Sicherheit* auf „Dennoch öffnen“ klicken.
- **Windows:** Auf „Weitere Informationen“ und dann „Trotzdem ausführen“ klicken.

Wer das nicht möchte, startet die App wie im nächsten Abschnitt direkt mit Python.

## Start mit Python

Nötig sind Python ab 3.9 und Tk ab 8.6.

| System | Vorbereitung | Start im Projektordner |
|---|---|---|
| macOS | Python von [python.org](https://www.python.org/downloads/) **oder** `brew install python python-tk` | `python3 sk_app.py` |
| Debian/Ubuntu | `sudo apt install python3-tk` | `python3 sk_app.py` |
| Windows | Python von [python.org](https://www.python.org/downloads/), dabei „tcl/tk and IDLE“ angehakt lassen | `py sk_app.py` |

**Achtung auf macOS:** Das mitgelieferte Apple-Python (`/usr/bin/python3`) nicht verwenden. Es bringt
nur das veraltete Tk 8.5 mit. Die App erkennt das und sagt, was zu tun ist.

## Die erste Familienrunde

1. **Familie anlegen:** Beim ersten Start Namen eintippen, jeweils Enter. Ab 2 Personen auf „Weiter“.
2. **Neue Entscheidung:** „Steine legen“ wählen, wenn es mehrere Ideen gibt. Frage eintippen, Enter. Ideen eintippen, jeweils Enter. Wer nicht da ist,
   wird weggetippt. „Alles bleibt, wie es ist“ steht immer mit zur Wahl.
3. **Los geht's:** Reihum bewerten. Die App sagt, wer dran ist. Zu jeder Idee tippt man 0, 1 oder 2
   an (Tasten gehen auch). Am Ende prüft jede Person ihre Zahlen und tippt auf „Fertig“.
4. **Ergebnis:** Der kleinste Haufen Steine gewinnt. Unter „Hier nachfragen“ steht, wer etwas gar
   nicht möchte. Sprecht darüber.
5. **So machen wir's** legt die Entscheidung ins Archiv. Dort lässt sie sich auch wieder löschen.
   **Vorschläge verbessern** startet eine neue Runde mit denselben Ideen, die ihr dann anpassen könnt.

### Alle fragen (Konsent)

Für einen einzelnen Vorschlag, zum Beispiel eine Regel, wählt ihr am Anfang „Alle fragen“. Reihum antwortet
jede Person auf „Kannst du damit leben?“ mit „Ja“ oder „Nein, weil …“. Erst wenn alle gefragt sind, werden die
Gründe gezeigt. Dann passt ihr den Vorschlag an und fragt noch einmal, bis niemand mehr Nein sagt. Auf Wunsch
fragt die App nach 1 Woche, 4 Wochen oder 3 Monaten auf der Startseite, ob es noch passt.

![Alle fragen: Bei einem Nein ändert ihr den Vorschlag, bis alle damit leben können](animation/alle-fragen-de.gif)

*[In English](animation/alle-fragen-en.gif)*

Auch nach „Steine legen“ könnt ihr beim Ergebnis noch „Können alle damit leben?“ antippen.

Unter „Mehr Optionen“ gibt es die genaue Skala von 0 bis 10 und die sofort sichtbaren Zahlen.
„Alle eingeben“ ist für eine Person gedacht, die alle Zahlen in eine Tabelle tippt.

## Daten und Sicherung

- Alles liegt in einer Datei: `~/.sk_family/data.json` (unter Windows
  `C:\Users\NAME\.sk_family\data.json`). Die Umgebungsvariable `SK_FAMILY_DATA` legt einen
  anderen Pfad fest.
- **Sichern:** App schließen und die Datei kopieren. **Zurückholen:** Kopie an dieselbe Stelle legen.
- Gespeichert wird nach jeder Änderung.
- Ist die Datei beschädigt, benennt die App sie in `data.json.defekt-<Zeitstempel>` um, startet leer
  und zeigt einen Hinweis. Es geht nichts stillschweigend verloren.

## Tests

```
python3 -m unittest test_sk_engine -v
python3 -m unittest test_sk_app -v
```

Die GUI-Tests öffnen echte Fenster. Währenddessen nicht tippen. Ohne Bildschirm werden sie als
übersprungen gemeldet; unter Linux hilft `xvfb-run -a`.

Bei jedem Push laufen die Tests auf macOS, Windows und Linux (GitHub Actions) und die Programme
werden gebaut. Ein Tag wie `v1.0.0` veröffentlicht sie als Release.

`python3 -m unittest test_web` prüft, ob die HTML-Version gleich rechnet und dieselben Texte zeigt wie die App
(braucht Node).

Aufbau: `sk_engine.py` enthält Fachlogik und Daten, `sk_app.py` die Oberfläche und alle Texte.

## Annahmen

- **Beschreibung** gehört zur einzelnen Idee, nicht zur Frage, weil sie beim Bewerten hilft.
- **Autorin oder Autor** ist auf „Von allen“ vorbelegt; so muss niemand etwas auswählen.
- **Längen:** Name 20, Idee 80, Frage 140, Beschreibung 300 Zeichen, damit alles lesbar bleibt.
- **Farben** sind je Person nur einmal wählbar, sonst wären die Steine nicht zuzuordnen.
- **Titel der Null-Lösung** sind in beiden Sprachen vergeben, sonst stünde sie doppelt da.
- **Sichtbarkeit** ist wie die Skala ab der ersten Bewertung fest, sonst ließen sich geheime Werte
  nachträglich aufdecken.
- **Während der Bewertung** können alle bis auf die letzte Person entfernt werden. Die Grenze von 2
  Anwesenden gilt nur für den Start, sonst ließe sich eine Entscheidung nie abschließen.
- **Ohne Frage geht es nicht los**, sonst wüsste im Archiv niemand mehr, worum es ging.
- **Rückfrage beim Entfernen** lautet „Die Bewertungen von Mia werden gelöscht“ statt „Ihre
  Bewertungen“, weil die App das Geschlecht nicht kennt.
- **„Vorschläge verbessern“** geht auch bei abgeschlossenen Entscheidungen im Archiv; diese behalten
  ihren Gewinner.
- **„Bewertung ändern“** ist ein zusätzlicher Knopf im Ergebnis, weil Werte bis zum Abschluss
  änderbar sind.
- **Eine Entscheidung entsteht erst mit der ersten Eingabe**, damit keine leeren Einträge liegen bleiben.
- **Eine getippte, aber noch nicht hinzugefügte Idee** wird beim Verlassen der Ansicht mitgespeichert.
- **Live-Zwischenstand:** Vollständig bewertete Ideen zeigen schon Summe und Rang; einen Gewinner
  gibt es erst, wenn alle fertig sind.
- **Doppelklick-Schutz:** Ein zweiter Klick an derselben Stelle zählt erst nach 0,45 Sekunden.
- **Nur ein Fenster zur Zeit:** Laufen zwei gleichzeitig, gewinnt die letzte Speicherung.

## Lizenz

[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.de): Nutzen, ändern und weitergeben
ist erlaubt, wenn Bernd Brägelmann als Urheber genannt wird und veränderte Fassungen unter derselben
Lizenz stehen. Der volle Text steht in [LICENSE](LICENSE).
