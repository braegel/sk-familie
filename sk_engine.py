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
