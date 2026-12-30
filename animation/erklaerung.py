"""Zeichnet die Erklär-Animation (DE und EN). Nur zum Neuerzeugen nötig, nicht für die App.

Aufruf auf einem Mac mit Pillow und ffmpeg: python animation/erklaerung.py [Ordner für Einzelbilder]
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

W, H, FPS, Z = 960, 600, 15, 2          # Z: doppelt so groß zeichnen, dann glatt verkleinern
BG, CARD, LINE, INK, MUTED = "#FBF3E4", "#FFFFFF", "#EADFC8", "#1F1B16", "#686256"
GREEN, DARKGREEN, RED = "#2E9E5B", "#1D6B3C", "#D64545"
LEUTE = [("Anna", "#2D6CDF", "white"), ("Ben", "#E8833A", INK), ("Mia", "#2E9E5B", INK)]
# Steine je Person für Schwimmbad, Kino, "Alles bleibt"
WERTE = [(0, 1, 1), (2, 0, 1), (1, 0, 2)]
TEXTE = {
    "de": dict(
        frage="Was machen wir am Samstag?", ideen=["Schwimmbad", "Kino", "Alles bleibt,\nwie es ist"],
        nicht="Nicht: Was ist am schönsten?", sondern="Sondern: Was stört uns am wenigsten?",
        regel="Jeder legt Steine.", steine=["Ist okay\nfür mich", "Stört mich\netwas", "Will ich\ngar nicht"],
        kein="kein Stein", dran="{} legt Steine",
        gewinnt="Der kleinste Haufen gewinnt!", fazit="Kino stört uns am wenigsten.",
        frag1="Ben will gar nicht ins Schwimmbad.", frag2="Fragt nach: Was müsste anders sein?"),
    "en": dict(
        frage="What shall we do on Saturday?", ideen=["Swimming", "Cinema", "Everything\nstays as it is"],
        nicht="Not: What is the most fun?", sondern="But: What bothers us the least?",
        regel="Everyone puts down stones.",
        steine=["Fine\nwith me", "Bothers me\na bit", "I really don't\nwant this"],
        kein="no stone", dran="{} puts down stones",
        gewinnt="The smallest pile wins!", fazit="Cinema bothers us the least.",
        frag1="Ben really doesn't want to go swimming.", frag2="Ask: What would have to change?"),
}
FONT = "/System/Library/Fonts/Avenir Next.ttc"


def schrift(groesse, fett=True):
    return ImageFont.truetype(FONT, groesse * Z, index=0 if fett else 5)


def weich(t):
    """Sanft anfahren und abbremsen, begrenzt auf 0 bis 1."""
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


class Bild:
    def __init__(self):
        self.img = Image.new("RGB", (W * Z, H * Z), BG)
        self.d = ImageDraw.Draw(self.img)

    def text(self, x, y, text, groesse, farbe=INK, fett=True, da=1.0):
        """Mittig gesetzt; `da` blendet aus der Hintergrundfarbe ein."""
        if da <= 0:
            return
        if da < 1:
            maske = Image.new("L", self.img.size, 0)
            ImageDraw.Draw(maske).multiline_text((x * Z, y * Z), text, font=schrift(groesse, fett),
                                                 fill=int(255 * da), anchor="mm", align="center")
            self.img.paste(Image.new("RGB", self.img.size, farbe), (0, 0), maske)
        else:
            self.d.multiline_text((x * Z, y * Z), text, font=schrift(groesse, fett), fill=farbe,
                                  anchor="mm", align="center")

    def karte(self, x, y, w, h, fuellung=CARD, rand=LINE, dicke=2):
        self.d.rounded_rectangle([(x - w / 2) * Z, (y - h / 2) * Z, (x + w / 2) * Z, (y + h / 2) * Z],
                                 18 * Z, fill=fuellung, outline=rand, width=dicke * Z)

    def stein(self, x, y, farbe=CARD, schriftfarbe=INK, buchstabe="", w=66, h=50):
        self.d.ellipse([(x - w / 2) * Z, (y - h / 2) * Z, (x + w / 2) * Z, (y + h / 2) * Z],
                       fill=farbe, outline=INK, width=2 * Z)
        if buchstabe:
            self.text(x, y, buchstabe, 24, schriftfarbe)

    def person(self, x, y, nr, aktiv):
        name, farbe, sf = LEUTE[nr]
        r = 34 if aktiv else 26
        self.d.ellipse([(x - r) * Z, (y - r) * Z, (x + r) * Z, (y + r) * Z], fill=farbe, outline=INK,
                       width=(4 if aktiv else 2) * Z)
        self.text(x, y, name[0], 30 if aktiv else 22, sf)


SPALTEN = (190, 480, 770)
BODEN = 480


def platz(spalte, n):
    """Ort des n-ten Steins: unten zwei, darüber einer, dann noch einer."""
    dx, lage = [(-34, 0), (34, 0), (0, 1), (0, 2)][n]
    if sum(w[spalte] for w in WERTE) == 1:
        dx = 0                          # ein einzelner Stein liegt in der Mitte
    return SPALTEN[spalte] + dx, BODEN - 30 - lage * 40


def ideenkarten(b, texte, da=(1, 1, 1), sieger=0.0):
    for i, x in enumerate(SPALTEN):
        if da[i] <= 0:
            continue
        gewinnt = sieger > 0 and i == 1
        b.karte(x, 205 + 30 * (1 - da[i]), 250, 96, "#E7F4EB" if gewinnt else CARD,
                GREEN if gewinnt else LINE, 5 if gewinnt else 2)
        b.text(x, 205 + 30 * (1 - da[i]), texte["ideen"][i], 25)


def szene_frage(b, t, x):
    b.text(480, 90, x["frage"], 42, da=weich(t / .4))
    ideenkarten(b, x, [weich((t - .7 - .45 * i) / .4) for i in range(3)])


def szene_prinzip(b, t, x):
    b.text(480, 90, x["frage"], 42)
    ideenkarten(b, x)
    b.text(480, 370, x["nicht"], 34, MUTED, da=weich(t / .4))
    b.text(480, 450, x["sondern"], 42, da=weich((t - 1.3) / .4))


def szene_regel(b, t, x):
    b.text(480, 80, x["regel"], 42, da=weich(t / .4))
    for i, (sp, farbe) in enumerate(zip(SPALTEN, (GREEN, "#F2B233", RED))):
        if t < .5 + .8 * i:
            continue
        b.karte(sp, 330, 262, 330, farbe, INK, 2)
        sf = "white" if i == 2 else INK
        b.text(sp, 215, str(i), 54, sf)
        if i:
            for n in range(i):
                b.stein(sp + (n - (i - 1) / 2) * 78, 310)
        else:
            b.text(sp, 310, x["kein"], 26, sf, False)
        b.text(sp, 420, x["steine"][i], 29, sf)


def haufen(b, x, runde, t):
    """Alle Steine bis zur laufenden Person; ihre eigenen fliegen nacheinander herein."""
    b.d.line([(60 * Z, BODEN * Z), (900 * Z, BODEN * Z)], fill=INK, width=3 * Z)
    zahl, flug = [0, 0, 0], 0
    for wer in range(min(runde + 1, 3)):
        for sp in range(3):
            for _ in range(WERTE[wer][sp]):
                zx, zy = platz(sp, zahl[sp])
                zahl[sp] += 1
                if wer == runde:
                    s = weich((t - .45 - .4 * flug) / .45)
                    flug += 1
                    if s <= 0:
                        continue
                    sx, sy = 330 + 150 * wer, 90
                    zx, zy = sx + (zx - sx) * s, sy + (zy - sy) * s
                b.stein(zx, zy, LEUTE[wer][1], LEUTE[wer][2], LEUTE[wer][0][0])


def szene_legen(nr):
    def szene(b, t, x):
        ideenkarten(b, x)
        for i in range(3):
            b.person(330 + 150 * i, 90, i, i == nr)
        haufen(b, x, nr, t)
        b.text(480, 550, x["dran"].format(LEUTE[nr][0]), 32)
    return szene


def szene_ergebnis(b, t, x):
    b.text(480, 90, x["gewinnt"], 46, da=weich((t - .8) / .4))
    ideenkarten(b, x, sieger=1.0 if t > 1.2 else 0.0)
    haufen(b, x, 3, 9)
    for i, sp in enumerate(SPALTEN):
        if t > .1 + .2 * i:
            b.text(sp + 98, BODEN - 34, str(sum(w[i] for w in WERTE)), 44)
    if t > 1.2:
        b.text(480, 550, x["fazit"], 34, DARKGREEN)


def szene_nachfragen(b, t, x):
    b.text(480, 130, x["frag1"], 38, da=weich(t / .4))
    b.stein(435, 270, LEUTE[1][1], INK, "B", 100, 76)
    b.stein(545, 270, LEUTE[1][1], INK, "B", 100, 76)
    b.text(480, 415, x["frag2"], 42, da=weich((t - 1.1) / .4))


SZENEN = [(szene_frage, 3.2), (szene_prinzip, 4.0), (szene_regel, 4.6), (szene_legen(0), 2.4),
          (szene_legen(1), 2.7), (szene_legen(2), 2.7), (szene_ergebnis, 4.2), (szene_nachfragen, 4.4)]


def main():
    ziel = os.path.dirname(os.path.abspath(__file__))
    for sprache, texte in TEXTE.items():
        with tempfile.TemporaryDirectory() as tmp:
            ordner = os.path.join(sys.argv[1], sprache) if len(sys.argv) > 1 else tmp
            os.makedirs(ordner, exist_ok=True)
            nr = 0
            for szene, dauer in SZENEN:
                for i in range(round(dauer * FPS)):
                    b = Bild()
                    szene(b, i / FPS, texte)
                    b.img.resize((W, H), Image.LANCZOS).save(os.path.join(ordner, "%04d.png" % nr))
                    nr += 1
            quelle = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                      os.path.join(ordner, "%04d.png")]
            name = os.path.join(ziel, "so-gehts-" + sprache)
            subprocess.run(quelle + ["-vf", "scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96"
                                     ":stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle",
                                     name + ".gif"], check=True)
            subprocess.run(quelle + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags",
                                     "+faststart", name + ".mp4"], check=True)
            print(sprache, nr / FPS, "Sekunden")


if __name__ == "__main__":
    main()
