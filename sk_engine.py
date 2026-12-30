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
    create_with(aktion)           -> id; anlegen und erste Eingabe in einem Schritt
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

    set_method(id, "stones"|"consent")          Steine legen oder alle fragen
    start_consent(id, vorschlag)  nach den Steinen: Können alle mit dem Gewinner leben?
    answer(id, person, ok, reason="") / consent_progress(id)
    revise(id, text) / stop_consent(id)

    close(id, review_days=None)   -> Archiv-id (gleich der Entscheidungs-id)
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
METHODS = ("stones", "consent")
LANGUAGES = ("de", "en")
MIN_PEOPLE, MAX_PEOPLE = 2, 10
MAX_NAME, MAX_TITLE, MAX_QUESTION, MAX_DESCRIPTION = 20, 80, 140, 300
MAX_CONSENT = 140       # ein Vorschlag, über den alle gefragt werden, darf länger sein
_KEEP = object()                        # Kennzeichen für "nicht ändern"


class SKError(Exception):
    """Fachlicher Fehler mit Code; `details` enthält Angaben für die Meldung."""

    def __init__(self, code, **details):
        super().__init__(code)
        self.code = code
        self.details = details


def _visible(char):
    """Falsch für unsichtbare Zeichen, auch für die Leerzeichen-Buchstaben U+3164 und U+2800."""
    return unicodedata.category(char) not in ("Cf", "Zs", "Mn") and char not in "\u3164\u2800"


def clean_text(text):
    """Entfernt Steuerzeichen und überflüssige Leerräume.

    Unsichtbare Formatzeichen bleiben erhalten (Emojis brauchen sie), ein Text
    nur aus solchen Zeichen gilt aber als leer.
    """
    text = str(text or "").encode("utf-8", "ignore").decode("utf-8")
    text = "".join(" " if unicodedata.category(c) == "Cc" else c for c in text)
    text = " ".join(text.split())
    if not any(_visible(c) for c in text):
        return ""
    return text


def _key(text):
    """Vergleichsform: ohne Unterschied zwischen groß/klein und Leerräumen."""
    text = "".join(c for c in clean_text(text) if unicodedata.category(c) != "Cf")
    return unicodedata.normalize("NFKC", text).casefold()


def _new_id():
    return uuid.uuid4().hex[:12]


def _change(method):
    """Macht eine Methode zur Transaktion: ganz oder gar nicht, danach speichern.

    Bei verschachtelten Aufrufen speichert nur der äußerste.
    """

    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        before = copy.deepcopy(self._data)
        self._depth += 1
        try:
            result = method(self, *args, **kwargs)
            if self._depth == 1 and self._data != before:
                self._save()
            return result
        except BaseException:
            self._data = before
            raise
        finally:
            self._depth -= 1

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
            "profiles": [], "decisions": [], "archive": []}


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


def _is_text(value):
    return isinstance(value, str) and bool(value.strip())


def _check_date(text):
    _require(re.match(r"\d{4}-\d\d-\d\dT\d\d:\d\d", text))
    datetime.datetime.fromisoformat(text)


def _check_people(people):
    _require(isinstance(people, list))
    for person in people:
        _require(isinstance(person["id"], str) and _is_text(person["name"])
                 and re.fullmatch(r"#[0-9A-F]{6}", person["color"]))
    _require(len({p["id"] for p in people}) == len(people))


def _upgrade(data):
    """Ergänzt Felder, die es in Dateien vor Version 1.2 noch nicht gab."""
    for entry in data["decisions"] + data["archive"]:
        entry.setdefault("method", "stones")
        entry.setdefault("consent", None)
    for entry in data["archive"]:
        entry.setdefault("review", None)


def _check_consent(consent, people, archived):
    _require(_is_text(consent["text"]) and isinstance(consent["proposal"], str))
    _require(set(consent["answers"]) <= people)
    for answer in consent["answers"].values():
        _require(isinstance(answer["ok"], bool) and isinstance(answer["reason"], str)
                 and (answer["ok"] or _is_text(answer["reason"])))
    for entry in consent["log"]:
        _require(_is_text(entry["text"]) and all(
            _is_text(o["name"]) and _is_text(o["reason"]) for o in entry["objections"]))
    if archived:
        _require(set(consent["answers"]) == people and all(a["ok"] for a in consent["answers"].values()))


def _check_decision(d, people, archived):
    """Prüft eine offene (archived=False) oder abgelegte Entscheidung."""
    asking = d["consent"] is not None
    _require(d["method"] in METHODS)
    if asking:
        _check_consent(d["consent"], people, archived)
    if archived:
        _require(asking or d["method"] == "stones")
    else:
        _require(asking == (d["phase"] == "consent"))
    _require(_is_text(d["id"]) and isinstance(d["question"], str))
    _require(type(d["round"]) is int and (d["previous"] is None or isinstance(d["previous"], str)))
    _require(d["scale"] in SCALES and d["visibility"] in VISIBILITIES)
    _check_date(d["created"])
    proposals = d["proposals"]
    _require([v["null"] for v in proposals] == [False] * (len(proposals) - 1) + [True])
    _require(len({v["id"] for v in proposals}) == len(proposals))
    for v in proposals:
        _require(isinstance(v["id"], str) and isinstance(v["description"], str)
                 and isinstance(v["title"], str) and (v["null"] or _is_text(v["title"]))
                 and (v["author"] is None or isinstance(v["author"], str)))
    ids = {v["id"] for v in proposals}
    _require(isinstance(d["ratings"], dict) and set(d["ratings"]) <= people)
    for row in d["ratings"].values():
        _require(set(row) <= ids
                 and all(_is_int(v, 0, SCALES[d["scale"]]) for v in row.values()))
    if d["method"] == "consent":
        _require(not d["ratings"] and (not archived or people))
    elif archived or asking:
        # Abgelegt oder nachgefragt wird nur, was vollständig bewertet ist
        _require(people and set(d["ratings"]) == people
                 and all(set(row) == ids for row in d["ratings"].values()))


def _check_data(data):
    """Prüft den Aufbau der geladenen Datei; wirft bei jeder Abweichung."""
    _require(isinstance(data, dict) and data["schema_version"] == SCHEMA_VERSION)
    settings = data["settings"]
    _require(set(settings) == set(_empty_data()["settings"])
             and all(_setting_ok(k, v) for k, v in settings.items()))
    _check_people(data["profiles"])
    _require(len(data["profiles"]) <= MAX_PEOPLE)
    known = {p["id"] for p in data["profiles"]}
    _require(isinstance(data["decisions"], list) and isinstance(data["archive"], list))
    for d in data["decisions"]:
        _require(d["phase"] in ("collect", "rate", "consent") and isinstance(d["present"], list)
                 and set(d["present"]) <= known)
        _require(all(v["author"] is None or v["author"] in known for v in d["proposals"]))
        _check_decision(d, set(d["present"]), False)
    for a in data["archive"]:
        _check_people(a["people"])
        _check_people(a["absent"])
        _check_decision(a, {p["id"] for p in a["people"]}, True)
        _require(a["status"] in ("done", "continued") and _is_int(a["threshold"], 1, 10))
        _check_date(a["closed"])
        if a["review"] is not None:
            _require(re.fullmatch(r"\d{4}-\d\d-\d\d", a["review"]))
            datetime.date.fromisoformat(a["review"])
        for entry in a["log"]:
            _check_date(entry["date"])
            _require(isinstance(entry["name"], str) and isinstance(entry["title"], str)
                     and isinstance(entry["null"], bool)
                     and type(entry["old"]) is int and type(entry["new"]) is int)


def initials(people):
    """Ein Buchstabe je Person; bei gleicher Initiale zwei Buchstaben des Namens."""
    first = {p["id"]: next(filter(_visible, p["name"]), "?").upper() for p in people}
    result, used = {}, set()
    for person in people:
        pid, letter = person["id"], first[person["id"]]
        options = [letter]
        if list(first.values()).count(letter) > 1:
            rest = [c.lower() for c in person["name"][1:] if c.isalnum()]
            options = [letter + c for c in rest]
        # Notnagel für Namen wie "A" neben "Aa" oder "ß" neben "Ss": Ziffern
        options += [letter[0] + c for c in "1234567890"]
        result[pid] = next(o for o in options if o.casefold() not in used)
        used.add(result[pid].casefold())
    return result


def _evaluate(decision, people, absent, threshold, ratings, final):
    """Rechnet Summen, Ränge und Gewinner aus.

    rows:   je Vorschlag id, title, description, null, values {person: Wert|None},
            sum, rank (beide None, solange Werte fehlen), winner, strong [person]
    strong: große Widerstände {proposal, title, null, person, name, value},
            Gewinner zuerst
    `final` ist nur wahr, wenn es Gewinner geben darf.
    """
    limit = SCALES["quick"] if decision["scale"] == "quick" else threshold
    rows = []
    for proposal in decision["proposals"]:
        values = {p["id"]: ratings.get(p["id"], {}).get(proposal["id"]) for p in people}
        full = bool(values) and None not in values.values()
        rows.append({
            "id": proposal["id"], "title": proposal["title"],
            "description": proposal["description"], "null": proposal["null"],
            "values": values, "sum": sum(values.values()) if full else None, "rank": None,
            "winner": False,
            "strong": [pid for pid, v in values.items() if v is not None and v >= limit]})
    sums = [row["sum"] for row in rows if row["sum"] is not None]
    for row in rows:
        if row["sum"] is not None:
            row["rank"] = 1 + sum(1 for s in sums if s < row["sum"])
            row["winner"] = final and row["rank"] == 1
    names = {p["id"]: p["name"] for p in people}
    # sorted ist stabil: innerhalb der Gruppen bleibt die Reihenfolge der Vorschläge
    strong = [{"proposal": row["id"], "title": row["title"], "null": row["null"],
               "person": pid, "name": names[pid], "value": row["values"][pid]}
              for row in sorted(rows, key=lambda r: not r["winner"]) for pid in row["strong"]]
    return {"complete": final, "scale": decision["scale"], "threshold": threshold,
            "people": people, "absent": absent, "rows": rows, "strong": strong,
            "winners": [row["id"] for row in rows if row["winner"]]}


class Store:
    """Alle Daten einer Familie."""

    def __init__(self, path=None, reserved_titles=()):
        self.path = os.path.realpath(path or default_path())
        self._reserved = {_key(t) for t in reserved_titles}
        self.recovered = None
        self._depth = 0                 # Tiefe verschachtelter Änderungen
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
            data = json.loads(raw.decode("utf-8-sig"))
            _upgrade(data)
            _check_data(data)
            json.dumps(data, ensure_ascii=False).encode("utf-8")    # muss wieder speicherbar sein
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
        except (OSError, ValueError) as exc:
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
        name = clean_text(name)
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
        profile = self._profile(pid)
        if self._profile_in_use(pid):
            raise SKError("profile_in_use", name=profile["name"])
        self._data["profiles"].remove(profile)

    def _profile_in_use(self, pid):
        voters = [(d["present"], d) for d in self._data["decisions"]]
        voters += [([p["id"] for p in a["people"]], a) for a in self._data["archive"]]
        return any(pid in present or any(v["author"] == pid for v in d["proposals"])
                   for present, d in voters)

    # ---- Offene Entscheidungen -------------------------------------------
    def _decision(self, did):
        for decision in self._data["decisions"]:
            if decision["id"] == did:
                return decision
        raise SKError("decision_unknown")

    def _collecting(self, did):
        decision = self._decision(did)
        if decision["phase"] != "collect":
            raise SKError("not_collecting")
        return decision

    def _rating(self, did):
        decision = self._decision(did)
        if decision["phase"] != "rate":
            raise SKError("not_rating")
        return decision

    def open_decisions(self):
        return copy.deepcopy(self._data["decisions"][::-1])

    def decision(self, did):
        return copy.deepcopy(self._decision(did))

    @staticmethod
    def _check_question(text):
        text = clean_text(text)
        if len(text) > MAX_QUESTION:
            raise SKError("question_too_long", max=MAX_QUESTION)
        return text

    @_change
    def create_decision(self, question=""):
        settings = self._data["settings"]
        decision = {
            "id": _new_id(), "question": self._check_question(question), "created": _now(),
            "round": 1, "previous": None, "phase": "collect",
            "scale": settings["default_scale"], "visibility": settings["default_visibility"],
            "present": [p["id"] for p in self._data["profiles"]],
            "proposals": [{"id": _new_id(), "title": "", "description": "", "author": None,
                           "null": True}],
            "ratings": {}, "method": "stones", "consent": None}
        self._data["decisions"].append(decision)
        return decision["id"]

    @_change
    def create_with(self, action):
        """Legt an und führt `action(id)` aus; scheitert das, entsteht auch nichts."""
        did = self.create_decision()
        action(did)
        return did

    @_change
    def delete_decision(self, did):
        self._data["decisions"].remove(self._decision(did))

    @_change
    def set_question(self, did, text):
        self._collecting(did)["question"] = self._check_question(text)

    @_change
    def set_method(self, did, method):
        """„stones“: mehrere Ideen, Steine legen. „consent“: ein Vorschlag, alle fragen."""
        if method not in METHODS:
            raise SKError("setting_invalid", key="method")
        self._collecting(did)["method"] = method

    @_change
    def set_scale(self, did, scale):
        if scale not in SCALES:
            raise SKError("setting_invalid", key="scale")
        decision = self._decision(did)
        if decision["ratings"] and decision["scale"] != scale:
            raise SKError("scale_locked")
        decision["scale"] = scale

    @_change
    def set_visibility(self, did, visibility):
        if visibility not in VISIBILITIES:
            raise SKError("setting_invalid", key="visibility")
        decision = self._decision(did)
        if decision["ratings"] and decision["visibility"] != visibility:
            raise SKError("visibility_locked")
        decision["visibility"] = visibility

    # ---- Vorschläge ------------------------------------------------------
    @staticmethod
    def _proposal(decision, vid):
        for proposal in decision["proposals"]:
            if proposal["id"] == vid:
                return proposal
        raise SKError("proposal_unknown")

    def _check_title(self, decision, title, own_id=None):
        title = clean_text(title)
        if not title:
            raise SKError("proposal_title_empty")
        longest = MAX_CONSENT if decision["method"] == "consent" else MAX_TITLE
        if len(title) > longest:
            raise SKError("proposal_title_too_long", max=longest)
        taken = {_key(v["title"]) for v in decision["proposals"]
                 if v["id"] != own_id and not v["null"]}
        if _key(title) in taken | self._reserved:
            raise SKError("proposal_title_taken", title=title)
        return title

    @staticmethod
    def _check_description(text):
        text = clean_text(text)
        if len(text) > MAX_DESCRIPTION:
            raise SKError("description_too_long", max=MAX_DESCRIPTION)
        return text

    def _check_author(self, author):
        return None if author is None else self._profile(author)["id"]

    @_change
    def add_proposal(self, did, title, description="", author=None):
        decision = self._collecting(did)
        proposal = {"id": _new_id(), "title": self._check_title(decision, title),
                    "description": self._check_description(description),
                    "author": self._check_author(author), "null": False}
        decision["proposals"].insert(-1, proposal)      # Null-Lösung bleibt hinten
        return proposal["id"]

    @_change
    def update_proposal(self, did, vid, title=None, description=None, author=_KEEP):
        decision = self._collecting(did)
        proposal = self._proposal(decision, vid)
        if proposal["null"]:
            raise SKError("null_protected")
        if title is not None:
            proposal["title"] = self._check_title(decision, title, vid)
        if description is not None:
            proposal["description"] = self._check_description(description)
        if author is not _KEEP:
            proposal["author"] = self._check_author(author)

    @_change
    def delete_proposal(self, did, vid):
        decision = self._collecting(did)
        proposal = self._proposal(decision, vid)
        if proposal["null"]:
            raise SKError("null_protected")
        decision["proposals"].remove(proposal)

    # ---- Anwesenheit -----------------------------------------------------
    @_change
    def set_present(self, did, pid, present, drop_ratings=False):
        decision = self._decision(did)
        name = self._profile(pid)["name"]
        given = decision["ratings"]
        if decision["phase"] == "consent":
            if given:                   # Nachfrage zum Ergebnis: Die Runde steht fest
                raise SKError("not_collecting")
            given = decision["consent"]["answers"]
        if not present and pid in decision["present"]:
            if decision["phase"] != "collect" and len(decision["present"]) == 1:
                raise SKError("last_person")
            if pid in given:
                if not drop_ratings:
                    raise SKError("person_has_ratings", name=name)
                del given[pid]
        chosen = set(decision["present"]) - {pid} | ({pid} if present else set())
        decision["present"] = [p["id"] for p in self._data["profiles"] if p["id"] in chosen]

    # ---- Phasen ----------------------------------------------------------
    @_change
    def start_rating(self, did):
        decision = self._collecting(did)
        if not decision["question"]:
            raise SKError("question_empty")
        if len(decision["proposals"]) < 2:
            raise SKError("no_own_proposal")
        if len(decision["present"]) < MIN_PEOPLE:
            raise SKError("too_few_present", min=MIN_PEOPLE)
        if decision["method"] == "consent":
            if len(decision["proposals"]) > 2:
                raise SKError("one_proposal")
            self._ask(decision, decision["proposals"][0])
        else:
            decision["phase"] = "rate"

    @_change
    def back_to_collect(self, did):
        decision = self._rating(did)
        if decision["ratings"]:
            raise SKError("already_rated")
        decision["phase"] = "collect"

    # ---- Bewerten --------------------------------------------------------
    @_change
    def rate(self, did, pid, vid, value):
        decision = self._rating(did)
        if pid not in decision["present"]:
            raise SKError("person_not_present")
        self._proposal(decision, vid)
        if not _is_int(value, 0, SCALES[decision["scale"]]):
            raise SKError("rating_invalid", max=SCALES[decision["scale"]])
        decision["ratings"].setdefault(pid, {})[vid] = value

    def own_ratings(self, did, pid):
        return dict(self._decision(did)["ratings"].get(pid, {}))

    def progress(self, did):
        decision = self._decision(did)
        count = len(decision["proposals"])
        rated = {pid: len(decision["ratings"].get(pid, {})) for pid in decision["present"]}
        open_ = [pid for pid in decision["present"] if rated[pid] < count]
        return {"done": [pid for pid in decision["present"] if rated[pid] == count],
                "open": open_, "next": open_[0] if open_ else None,
                "rated": sum(rated.values()), "total": count * len(rated),
                "complete": decision["phase"] == "rate" and not open_}

    # ---- Auswerten -------------------------------------------------------
    def evaluate(self, did):
        """Ergebnis oder Zwischenstand; bei "verdeckt" ohne Werte, bis alle fertig sind."""
        decision = self._decision(did)
        complete = self.progress(did)["complete"]
        people = [p for p in self.profiles() if p["id"] in decision["present"]]
        absent = [p for p in self.profiles() if p["id"] not in decision["present"]]
        reveal = complete or decision["visibility"] == "live"
        return _evaluate(decision, people, absent, self._data["settings"]["threshold"],
                         decision["ratings"] if reveal else {}, complete)

    # ---- Sammeleingabe ---------------------------------------------------
    @staticmethod
    def _parse_table(decision, table):
        """Liest eine Tabelle aus Texten oder Zahlen; leere Felder fallen weg."""
        highest = SCALES[decision["scale"]]
        parsed, bad = [], []
        for pid, row in table.items():
            for vid, value in row.items():
                if isinstance(value, str):
                    value = value.strip()
                    if re.fullmatch(r"[0-9]{1,3}", value):
                        value = int(value)
                if value is None or value == "":
                    continue
                if _is_int(value, 0, highest):
                    parsed.append((pid, vid, value))
                else:
                    bad.append((pid, vid))
        if bad:
            raise SKError("rating_invalid", max=highest, fields=bad)
        return parsed

    @_change
    def rate_many(self, did, table):
        decision = self._rating(did)
        for pid, vid, value in self._parse_table(decision, table):
            if pid not in decision["present"]:
                raise SKError("person_not_present")
            self._proposal(decision, vid)
            decision["ratings"].setdefault(pid, {})[vid] = value

    # ---- Alle fragen (Konsent) -------------------------------------------
    @staticmethod
    def _ask(decision, proposal):
        decision["phase"] = "consent"
        decision["consent"] = {"proposal": proposal["id"], "text": proposal["title"],
                               "answers": {}, "log": []}

    def _asking(self, did):
        decision = self._decision(did)
        if decision["phase"] != "consent":
            raise SKError("not_asking")
        return decision

    @_change
    def start_consent(self, did, vid):
        """Fragt nach den Steinen noch, ob alle mit einem Gewinner leben können."""
        decision = self._rating(did)
        if not self.progress(did)["complete"]:
            raise SKError("not_complete")
        proposal = self._proposal(decision, vid)
        if proposal["null"] or vid not in self.evaluate(did)["winners"]:
            raise SKError("not_winner")
        self._ask(decision, proposal)

    @_change
    def answer(self, did, pid, ok, reason=""):
        decision, reason = self._asking(did), clean_text(reason)
        if pid not in decision["present"]:
            raise SKError("person_not_present")
        if not ok and not reason:
            raise SKError("reason_empty")
        if len(reason) > MAX_DESCRIPTION:
            raise SKError("description_too_long", max=MAX_DESCRIPTION)
        decision["consent"]["answers"][pid] = {"ok": bool(ok), "reason": "" if ok else reason}

    def consent_progress(self, did):
        """Wie `progress`, dazu in `objections`, wer Nein gesagt hat."""
        decision = self._asking(did)
        answers, present = decision["consent"]["answers"], decision["present"]
        open_ = [p for p in present if p not in answers]
        return {"done": [p for p in present if p in answers], "open": open_,
                "next": open_[0] if open_ else None, "rated": len(answers), "total": len(present),
                "complete": not open_,
                "objections": [p for p in present if p in answers and not answers[p]["ok"]]}

    @_change
    def revise(self, did, text):
        """Nach einem Nein: geänderter Vorschlag, und alle werden neu gefragt."""
        decision, progress, text = self._asking(did), self.consent_progress(did), clean_text(text)
        if not progress["complete"]:
            raise SKError("not_complete")
        if not progress["objections"]:
            raise SKError("no_objections")
        if not text:
            raise SKError("proposal_title_empty")
        if len(text) > MAX_CONSENT:
            raise SKError("proposal_title_too_long", max=MAX_CONSENT)
        consent = decision["consent"]
        consent["log"].append({"text": consent["text"], "objections": [
            {"name": self._profile(p)["name"], "reason": consent["answers"][p]["reason"]}
            for p in progress["objections"]]})
        consent.update(text=text, answers={})

    @_change
    def stop_consent(self, did):
        """Zurück zum Ergebnis der Steine oder zum Vorschlag; die Antworten fallen weg."""
        decision = self._asking(did)
        if decision["method"] == "consent":
            decision["phase"] = "collect"
            decision["proposals"][0]["title"] = decision["consent"]["text"]
        else:
            decision["phase"] = "rate"
        decision["consent"] = None

    def due_reviews(self, today=None):
        """Abgelegte Entscheidungen, die ihr noch einmal prüfen wolltet."""
        today = today or datetime.date.today().isoformat()
        return [a for a in self.archive() if a["review"] and a["review"] <= today]

    @_change
    def clear_review(self, aid):
        self._archived(aid)["review"] = None

    # ---- Archiv ----------------------------------------------------------
    def _archived(self, aid):
        for snapshot in self._data["archive"]:
            if snapshot["id"] == aid:
                return snapshot
        raise SKError("decision_unknown")

    def archive(self):
        return copy.deepcopy(self._data["archive"][::-1])

    def archived(self, aid):
        return copy.deepcopy(self._archived(aid))

    @_change
    def delete_archived(self, aid):
        """Löscht einen Eintrag; spätere Runden verlieren nur den Verweis darauf."""
        self._data["archive"].remove(self._archived(aid))
        for entry in self._data["archive"] + self._data["decisions"]:
            if entry["previous"] == aid:
                entry["previous"] = None

    def evaluate_archived(self, aid):
        """Rechnet ausschließlich mit den damals gespeicherten Angaben."""
        snapshot = self.archived(aid)
        done = snapshot["status"] == "done"
        result = _evaluate(snapshot, snapshot["people"], snapshot["absent"],
                           snapshot["threshold"], snapshot["ratings"], done)
        if not done:                    # weitergeführt: Summen ja, Rang und Gewinner nein
            for row in result["rows"]:
                row["rank"] = None
        return result

    def _move_to_archive(self, did, status, review=None):
        decision = self._decision(did)
        if decision["phase"] == "consent" and status == "done":
            progress = self.consent_progress(did)
            if progress["objections"] and progress["complete"]:
                raise SKError("objections_open")
        else:
            progress = self.progress(did)
        if not progress["complete"]:
            raise SKError("not_complete")
        names = {p["id"]: p["name"] for p in self._data["profiles"]}
        snapshot = {key: decision[key] for key in (
            "id", "question", "created", "round", "previous", "scale", "visibility", "ratings",
            "method", "consent")}
        snapshot.update(
            status=status, closed=_now(), review=review, threshold=self._data["settings"]["threshold"],
            people=[p for p in self.profiles() if p["id"] in decision["present"]],
            absent=[p for p in self.profiles() if p["id"] not in decision["present"]],
            proposals=[dict(v, author_name=names.get(v["author"])) for v in decision["proposals"]],
            log=[])
        self._data["decisions"].remove(decision)
        self._data["archive"].append(snapshot)
        return did

    @_change
    def close(self, did, review_days=None):
        review = review_days and (datetime.date.today() + datetime.timedelta(days=review_days)).isoformat()
        return self._move_to_archive(did, "done", review or None)

    @_change
    def new_round(self, did):
        """Neue Entscheidung in der Sammelphase mit allem außer den Bewertungen."""
        if any(d["id"] == did for d in self._data["decisions"]):
            self._move_to_archive(did, "continued")
        elif self._archived(did)["status"] == "continued":
            raise SKError("round_continued")
        old = self._archived(did)
        old["review"] = None            # wird ja jetzt besprochen
        consent, proposals = old["consent"], old["proposals"]
        if consent:                     # weiter geht es mit dem Satz, auf den ihr euch geeinigt habt
            agreed = dict(self._proposal(old, consent["proposal"]))
            if agreed["title"] != consent["text"]:
                agreed.update(title=consent["text"], description="")
            proposals = [agreed, proposals[-1]]
        known = {p["id"] for p in self._data["profiles"]}
        decision = {
            "id": _new_id(), "question": old["question"], "created": _now(),
            "round": old["round"] + 1, "previous": did, "phase": "collect",
            "scale": old["scale"], "visibility": old["visibility"],
            "present": [p["id"] for p in old["people"] if p["id"] in known],
            "proposals": [{"id": _new_id(), "title": v["title"], "description": v["description"],
                           "author": v["author"] if v["author"] in known else None,
                           "null": v["null"]} for v in proposals],
            "ratings": {}, "method": "consent" if consent else "stones", "consent": None}
        self._data["decisions"].append(decision)
        return decision["id"]

    @_change
    def correct(self, aid, table):
        """Ändert vorhandene Bewertungen im Archiv und protokolliert echte Änderungen."""
        snapshot = self._archived(aid)
        if snapshot["status"] == "continued":
            raise SKError("round_continued")
        if snapshot["consent"]:
            raise SKError("consent_fixed")
        names = {p["id"]: p["name"] for p in snapshot["people"]}
        changes = 0
        for pid, vid, value in self._parse_table(snapshot, table):
            if pid not in names:
                raise SKError("person_not_present")
            proposal = self._proposal(snapshot, vid)
            old = snapshot["ratings"][pid][vid]
            if old == value:
                continue
            snapshot["ratings"][pid][vid] = value
            snapshot["log"].append({
                "date": _now(), "person": pid, "name": names[pid], "proposal": vid,
                "title": proposal["title"], "null": proposal["null"], "old": old, "new": value})
            changes += 1
        return changes
