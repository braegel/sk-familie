"""SK-Familie: Fachlogik und Datenhaltung, ohne jeden GUI-Import.

Öffentliche API
===============

SKError(code, **details)
    Einzige Fehlerklasse. `code` ist ein Schlüssel wie "profile_name_empty";
    die Übersetzung in Text ist Sache der GUI.

initials(people) -> {id: "M"}
    Eindeutige Kürzel für Avatare.

Store(path=None, reserved_titles=())
    Hält alle Daten und speichert nach jeder Änderung. Ohne `path` gilt
    SK_FAMILY_DATA, sonst ~/.sk_family/data.json. `reserved_titles` sind die
    angezeigten Titel der Null-Lösung; sie gelten als vergeben.
    Jede Änderung gelingt ganz oder gar nicht. Alle Rückgaben sind Kopien.

    recovered                     Pfad der Sicherung, falls die Datei defekt war

    settings()                    language, default_scale, threshold, default_visibility
    update_settings(**werte)

    profiles()                    [{id, name, color}]
    add_profile(name, color)      -> id
    update_profile(id, name=None, color=None)
    delete_profile(id)

    open_decisions()              neueste zuerst
    decision(id)
    create_decision(question="")  -> id; alle Profile sind anwesend
    set_question(id, text) / set_scale(id, "quick"|"exact")
    set_visibility(id, "hidden"|"live") / delete_decision(id)

    add_proposal(id, title, description="", author=None)  -> Vorschlags-id
    update_proposal(id, vorschlag, title=None, description=None, author=...)
    delete_proposal(id, vorschlag)

    set_present(id, person, present, drop_ratings=False)
    start_rating(id) / back_to_collect(id)

    rate(id, person, vorschlag, wert)
    rate_many(id, {person: {vorschlag: wert}})   ganz oder gar nicht
    own_ratings(id, person)       nur die Werte dieser einen Person
    progress(id)                  done, open, next, rated, total, complete
    evaluate(id)                  Zwischenstand oder Ergebnis, siehe _evaluate

    close(id)                     -> Archiv-id (gleich der Entscheidungs-id)
    new_round(id)                 -> id der neuen Entscheidung

    archive()                     neueste zuerst
    archived(id) / evaluate_archived(id)
    correct(id, {person: {vorschlag: wert}})     -> Anzahl echter Änderungen
"""
import copy
import datetime
import functools
import json
import os
import re
import tempfile
import unicodedata
import uuid

SCHEMA_VERSION = 1
SCALES = {"quick": 2, "exact": 10}      # Skala -> höchster Wert
VISIBILITIES = ("hidden", "live")
LANGUAGES = ("de", "en")
MIN_PEOPLE, MAX_PEOPLE = 2, 10
MAX_NAME = 20


class SKError(Exception):
    """Fachlicher Fehler mit Code; `details` enthält Angaben für die Meldung."""

    def __init__(self, code, **details):
        super().__init__(code)
        self.code = code
        self.details = details


def _clean(text):
    """Entfernt Steuerzeichen und überflüssige Leerräume.

    Unsichtbare Formatzeichen bleiben erhalten (Emojis brauchen sie), ein Text
    nur aus solchen Zeichen gilt aber als leer.
    """
    text = str(text or "").encode("utf-8", "ignore").decode("utf-8")
    text = "".join(" " if unicodedata.category(c) == "Cc" else c for c in text)
    text = " ".join(text.split())
    if all(unicodedata.category(c) in ("Cf", "Zs", "Mn") for c in text):
        return ""
    return text


def _key(text):
    """Vergleichsform: ohne Unterschied zwischen groß/klein und Leerräumen."""
    return unicodedata.normalize("NFKC", _clean(text)).casefold()


def _new_id():
    return uuid.uuid4().hex[:12]


def _change(method):
    """Macht eine Methode zur Transaktion: ganz oder gar nicht, danach speichern."""

    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        before = copy.deepcopy(self._data)
        try:
            result = method(self, *args, **kwargs)
            if self._data != before:
                self._save()
            return result
        except BaseException:
            self._data = before
            raise

    return wrapper


def default_path():
    """Speicherort: Umgebungsvariable oder Ordner im Benutzerverzeichnis."""
    return os.environ.get("SK_FAMILY_DATA") or os.path.join(
        os.path.expanduser("~"), ".sk_family", "data.json")


def _now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def _empty_data():
    return {"schema_version": SCHEMA_VERSION,
            "settings": {"language": "de", "default_scale": "quick", "threshold": 8,
                         "default_visibility": "hidden"},
            "profiles": []}


def _is_int(value, low, high):
    """Echte Ganzzahl im Bereich; True und False zählen nicht."""
    return type(value) is int and low <= value <= high


def _setting_ok(key, value):
    if key == "threshold":
        return _is_int(value, 1, 10)
    allowed = {"language": LANGUAGES, "default_scale": tuple(SCALES),
               "default_visibility": VISIBILITIES}
    return value in allowed.get(key, ())


def _require(condition):
    if not condition:
        raise ValueError("Datei hat nicht den erwarteten Aufbau")


def _check_people(people):
    _require(isinstance(people, list))
    for person in people:
        _require(isinstance(person["id"], str) and isinstance(person["name"], str)
                 and re.fullmatch(r"#[0-9A-F]{6}", person["color"]))
    _require(len({p["id"] for p in people}) == len(people))


def _check_data(data):
    """Prüft den Aufbau der geladenen Datei; wirft bei jeder Abweichung."""
    _require(isinstance(data, dict) and data["schema_version"] == SCHEMA_VERSION)
    settings = data["settings"]
    _require(set(settings) == set(_empty_data()["settings"])
             and all(_setting_ok(k, v) for k, v in settings.items()))
    _check_people(data["profiles"])


class Store:
    """Alle Daten einer Familie."""

    def __init__(self, path=None, reserved_titles=()):
        self.path = os.path.realpath(path or default_path())
        self._reserved = {_key(t) for t in reserved_titles}
        self.recovered = None
        self._data = self._load()

    # ---- Datei -----------------------------------------------------------
    def _load(self):
        try:
            with open(self.path, "rb") as file:
                raw = file.read()
        except FileNotFoundError:
            return _empty_data()
        except OSError as exc:
            # Nicht lesbar heißt nicht kaputt: auf keinen Fall leer starten.
            raise SKError("load_failed", path=self.path) from exc
        try:
            data = json.loads(raw.decode("utf-8"))
            _check_data(data)
            return data
        except (ValueError, KeyError, TypeError, AttributeError, IndexError, RecursionError):
            self.recovered = self._set_aside()
            return _empty_data()

    def _set_aside(self):
        """Benennt die defekte Datei um, ohne eine ältere Sicherung zu ersetzen."""
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        base = target = "%s.defekt-%s" % (self.path, stamp)
        number = 1
        while os.path.exists(target):
            number += 1
            target = "%s-%d" % (base, number)
        try:
            os.rename(self.path, target)
        except OSError as exc:
            raise SKError("load_failed", path=self.path) from exc
        return target

    def _save(self):
        folder = os.path.dirname(self.path)
        temp = None
        try:
            os.makedirs(folder, exist_ok=True)
            handle, temp = tempfile.mkstemp(dir=folder, prefix=".data-", suffix=".tmp")
            with os.fdopen(handle, "w", encoding="utf-8") as file:
                json.dump(self._data, file, ensure_ascii=False, indent=1)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temp, self.path)
        except OSError as exc:
            if temp and os.path.exists(temp):
                os.unlink(temp)
            raise SKError("save_failed", path=self.path) from exc

    # ---- Einstellungen ---------------------------------------------------
    def settings(self):
        return dict(self._data["settings"])

    @_change
    def update_settings(self, **values):
        for key, value in values.items():
            if not _setting_ok(key, value):
                raise SKError("setting_invalid", key=key)
            self._data["settings"][key] = value

    # ---- Profile ---------------------------------------------------------
    def profiles(self):
        return copy.deepcopy(self._data["profiles"])

    def _profile(self, pid):
        for profile in self._data["profiles"]:
            if profile["id"] == pid:
                return profile
        raise SKError("profile_unknown")

    def _check_name(self, name, own_id=None):
        name = _clean(name)
        if not name:
            raise SKError("profile_name_empty")
        if len(name) > MAX_NAME:
            raise SKError("profile_name_too_long", max=MAX_NAME)
        if any(_key(p["name"]) == _key(name) and p["id"] != own_id
               for p in self._data["profiles"]):
            raise SKError("profile_name_taken", name=name)
        return name

    @staticmethod
    def _check_color(color):
        if not isinstance(color, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise SKError("profile_color_invalid")
        return color.upper()

    @_change
    def add_profile(self, name, color):
        name, color = self._check_name(name), self._check_color(color)
        if len(self._data["profiles"]) >= MAX_PEOPLE:
            raise SKError("too_many_profiles", max=MAX_PEOPLE)
        pid = _new_id()
        self._data["profiles"].append({"id": pid, "name": name, "color": color})
        return pid

    @_change
    def update_profile(self, pid, name=None, color=None):
        profile = self._profile(pid)
        if name is not None:
            profile["name"] = self._check_name(name, pid)
        if color is not None:
            profile["color"] = self._check_color(color)

    @_change
    def delete_profile(self, pid):
        self._data["profiles"].remove(self._profile(pid))
