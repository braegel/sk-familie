#!/usr/bin/env python3
"""SK-Familie: Oberfläche und alle Texte. Die Fachlogik steht in sk_engine.py."""
import sys
import time
import traceback

TK_HILFE = """\
SK-Familie braucht Tkinter mit Tk ab Version 8.6. {grund}

So geht es:
  macOS:          Python von https://www.python.org installieren
                  oder: brew install python python-tk
                  Das mitgelieferte Apple-Python (/usr/bin/python3) reicht nicht.
  Debian/Ubuntu:  sudo apt install python3-tk
  Windows:        Python von https://www.python.org installieren und
                  "tcl/tk and IDLE" angehakt lassen.

SK-Familie needs Tkinter with Tk 8.6 or newer. See the steps above.
"""


def _tk_fehlt(grund):
    """Beim Start verständlich melden, beim Import (Tests) als ImportError."""
    if __name__ == "__main__":
        print(TK_HILFE.format(grund=grund), file=sys.stderr)
        sys.exit(1)
    raise ImportError(grund)


try:
    import tkinter as tk
    from tkinter import font as tkfont
except ImportError:
    _tk_fehlt("Tkinter fehlt in diesem Python.")
if tk.TkVersion < 8.6:
    _tk_fehlt("Gefunden wurde nur Tk %s." % tk.TkVersion)

from sk_engine import (MAX_CONSENT, MAX_DESCRIPTION, MAX_NAME, MAX_PEOPLE, MAX_QUESTION, MAX_TITLE, SCALES,
                       SKError, Store, clean_text, initials)

# ---------------------------------------------------------------------------
# Texte
# ---------------------------------------------------------------------------
TEXTE = {
    "de": {
        "null": "Alles bleibt, wie es ist",
        "months": "Jan. Feb. März Apr. Mai Juni Juli Aug. Sep. Okt. Nov. Dez.",
        "date": "{day}. {month} {year}, {time} Uhr",
        "nav_home": "Entscheidungen", "nav_archive": "Archiv", "nav_family": "Familie",
        "nav_settings": "Einstellungen",
        "add": "Hinzufügen", "edit": "Ändern", "delete": "Löschen", "save": "Speichern",
        "cancel": "Abbrechen", "back": "Zurück", "done": "Fertig", "continue": "Weiter",
        "quit": "Beenden",
        "new_decision": "Neue Entscheidung", "home_title": "Was wollt ihr entscheiden?",
        "home_open": "Noch offen", "home_empty": "Gerade ist nichts offen.",
        "no_question": "(Noch keine Frage)", "phase_collect": "Ihr sammelt noch Ideen.",
        "phase_rate": "Ihr bewertet gerade: {x} von {y} bewertet.",
        "phase_result": "Alle sind fertig. Schaut euch das Ergebnis an.",
        "ask_delete": "„{question}“ löschen? Das geht nicht rückgängig.",
        "round": "Runde {n}", "see_previous": "Vorige Runde ansehen",
        "step1": "1 Vorschlagen", "step2": "2 Bewerten", "step3": "3 Auswerten",
        "status_collect": "Ihr sammelt Ideen.",
        "st_done": "Fertig:", "st_turn": "Dran:", "st_open": "Fehlt noch:",
        "rated": "{x} von {y} bewertet",
        "question_label": "Worum geht es?", "ideas_label": "Eure Ideen",
        "ideas_rule": "Schreibt nur Ideen auf, die wirklich gehen.",
        "ideas_many": "Mit weniger Ideen geht es schneller.",
        "null_note": "Ist immer dabei.", "by": "Von {name}",
        "present_label": "Wer ist dabei?", "present_help": "Tippt weg, wer nicht da ist.",
        "is_here": "ist da", "not_here": "nicht da",
        "more": "Mehr Optionen", "less": "Weniger Optionen",
        "next_desc": "Mehr zur nächsten Idee", "next_author": "Von wem ist die nächste Idee?",
        "edit_title": "Idee", "edit_desc": "Mehr dazu", "edit_author": "Von wem?",
        "everyone": "Von allen",
        "scale_label": "Wie wollt ihr bewerten?", "scale_quick": "Schnell: 0 bis 2",
        "scale_exact": "Genau: 0 bis 10",
        "vis_label": "Wann seht ihr die Zahlen?", "vis_hidden": "Wenn alle fertig sind",
        "vis_live": "Sofort",
        "start": "Los geht's",
        "turn": "Jetzt ist {name} dran", "i_am": "Ich bin {name}",
        "look_away": "Die anderen schauen kurz weg.",
        "turn_done": "{name} ist schon fertig. Etwas ändern?",
        "someone_else": "Ist jemand anders dran?",
        "all_done": "Alle sind fertig!", "to_result": "Zum Ergebnis",
        "change_who": "Wer will etwas ändern?", "is_done": "fertig", "is_open": "noch nicht fertig",
        "enter_all": "Alle eingeben", "who_is_here": "Wer ist dabei?",
        "back_to_ideas": "Zurück zu den Ideen", "live_title": "So steht es gerade",
        "ask_table": "Dann siehst du alle Zahlen, auch die geheimen. Trotzdem weiter?",
        "ask_table_yes": "Ja, zeigen",
        "ask_leave": "{name} ist doch nicht dabei. Die Bewertungen von {name} werden gelöscht.",
        "ask_leave_yes": "Ja, löschen",
        "people_help": "Tippt an, wer dazukommt oder weg muss.",
        "how_much": "Wie sehr stört dich das?", "idea_n": "Idee {i} von {n}",
        "q0": "Ist okay für mich", "q1": "Stört mich etwas", "q2": "Will ich gar nicht",
        "no_stone": "kein Stein",
        "e0": "0 = stört mich nicht", "e10": "10 = geht gar nicht",
        "exact_help": "Tippe eine Zahl an. Mit Tasten: Zahl drücken, dann Enter.",
        "quick_help": "Tippe an, was passt. Mit Tasten: 0, 1 oder 2.",
        "so_far": "Bisher gewählt: {v}",
        "review": "{name}, stimmt das so?",
        "winner_line": "{title} stört uns am wenigsten.",
        "tie_line": "Gleich gut! Besprecht am Tisch, was ihr nehmt.",
        "null_line": "Es bleibt, wie es ist. Vielleicht findet ihr noch eine bessere Idee?",
        "wins": "Gewinnt",
        "heap_line": "Der kleinste Haufen gewinnt.",
        "heap_help": "Jeder Stein heißt: Das stört jemanden.",
        "bar_line": "Der kürzeste Balken gewinnt.",
        "bar_help": "Je länger der Balken, desto mehr stört es.",
        "heaps_plain": "So sehr hat es euch gestört", "nobody": "Stört niemanden",
        "ask_title": "Hier nachfragen",
        "ask_line": "{name} möchte {title} gar nicht. Was müsste anders sein, damit es für "
                    "{name} okay ist?",
        "ask_null": "{name} möchte gar nicht, dass alles bleibt, wie es ist. Was müsste anders "
                    "sein, damit es für {name} okay ist?",
        "ask_none": "Hier ist nichts zu fragen. Niemand ist ganz dagegen.",
        "ask_from": "Ab der Zahl {n} fragt ihr nach.",
        "all_ratings": "Alle Bewertungen", "sum": "Summe", "rank": "Rang",
        "not_voted": "nicht abgestimmt",
        "accept": "So machen wir's", "improve": "Vorschläge verbessern",
        "change_rating": "Bewertung ändern", "saved_archive": "Gemerkt! Ihr findet es im Archiv.",
        "saved": "Gespeichert.",
        "table_title": "Alle Zahlen eingeben",
        "table_help": "Zahlen von 0 bis {max}. Leere Felder ändern nichts.",
        "ask_unsaved": "Deine Eingabe ist noch nicht gespeichert. Trotzdem weg hier?",
        "ask_unsaved_yes": "Ja, verwerfen",
        "archive_title": "Das habt ihr entschieden", "archive_empty": "Hier ist noch nichts.",
        "show": "Ansehen", "more_entries": "Ältere zeigen", "newer_entries": "Neuere zeigen", "result_was": "Ergebnis: {titles}",
        "continued": "Weitergeführt in einer neuen Runde",
        "continued_note": "Diese Runde habt ihr weitergeführt. Darum gibt es hier keinen Gewinner.",
        "correct": "Korrigieren", "correct_title": "Zahlen korrigieren",
        "log_title": "Das wurde korrigiert", "log_line": "{date}: {name} bei {title}: {old} → {new}",
        "corrected": "Korrigiert. Das Ergebnis ist neu berechnet.",
        "nothing_changed": "Es hat sich nichts geändert.",
        "family_title": "Eure Familie", "family_first": "Wer gehört zu eurer Familie?",
        "family_need": "Ihr braucht mindestens 2 Personen.", "name_label": "Name",
        "color_label": "Farbe", "color_taken": "Diese Farbe hat schon {name}.",
        "ask_person": "{name} löschen?",
        "set_title": "Einstellungen", "set_language": "Sprache",
        "set_scale": "So bewertet ihr meistens",
        "set_threshold": "Schwellenwert für „Genau“: Ab dieser Zahl fragt ihr nach",
        "set_vis": "Wann seht ihr die Zahlen?",
        "recovered": "Die gespeicherten Daten waren beschädigt. Ihr startet neu. "
                     "Die alte Datei liegt hier: {path}",
        "too_long": "Mehr als {max} Zeichen passen nicht.",
        "table_bad": "Bitte prüfen: {cells}. Erlaubt sind Zahlen von 0 bis {max}. "
                     "Es wurde nichts gespeichert.",
        "cell": "{name} bei {title}", "and_more": "und {n} weitere",
        "err_unexpected": "Das hat leider nicht geklappt. Eure Daten sind noch da.",
        "err_profile_name_empty": "Bitte gib einen Namen ein.",
        "err_profile_name_taken": "Den Namen {name} gibt es schon.",
        "err_profile_name_too_long": "Der Name ist zu lang. Höchstens {max} Zeichen.",
        "err_profile_color_invalid": "Bitte wähle eine Farbe.",
        "err_too_many_profiles": "Mehr als {max} Personen gehen nicht.",
        "err_profile_unknown": "Diese Person gibt es nicht mehr.",
        "err_profile_in_use": "{name} kommt in einer Entscheidung vor und kann nicht gelöscht werden.",
        "err_setting_invalid": "Diese Einstellung geht nicht.",
        "err_decision_unknown": "Diese Entscheidung gibt es nicht mehr.",
        "err_question_empty": "Schreibt zuerst auf, worum es geht.",
        "err_question_too_long": "Die Frage ist zu lang. Höchstens {max} Zeichen.",
        "err_proposal_title_empty": "Bitte schreibt eine Idee auf.",
        "err_proposal_title_too_long": "Die Idee ist zu lang. Höchstens {max} Zeichen.",
        "err_proposal_title_taken": "„{title}“ steht schon da.",
        "err_description_too_long": "Der Text ist zu lang. Höchstens {max} Zeichen.",
        "err_proposal_unknown": "Diese Idee gibt es nicht mehr.",
        "err_null_protected": "„Alles bleibt, wie es ist“ ist immer dabei.",
        "err_not_collecting": "Die Ideen stehen jetzt fest.",
        "err_not_rating": "Ihr sammelt noch Ideen.",
        "err_no_own_proposal": "Schreibt mindestens eine Idee auf.",
        "err_too_few_present": "Mindestens {min} müssen dabei sein. Holt zuerst jemanden dazu.",
        "err_last_person": "Eine Person muss dabei bleiben. Holt zuerst jemanden dazu.",
        "err_already_rated": "Jemand hat schon bewertet. Die Ideen stehen jetzt fest.",
        "err_scale_locked": "Jemand hat schon bewertet. Das bleibt jetzt so.",
        "err_visibility_locked": "Jemand hat schon bewertet. Das bleibt jetzt so.",
        "err_person_not_present": "Diese Person ist nicht dabei.",
        "err_person_has_ratings": "{name} hat schon bewertet.",
        "err_rating_invalid": "Erlaubt sind Zahlen von 0 bis {max}.",
        "err_not_complete": "Es sind noch nicht alle fertig.",
        "err_round_continued": "Diese Runde habt ihr weitergeführt. Ihr könnt sie nur ansehen.",
        "err_save_failed": "Speichern ging nicht. Ist der Speicher voll? Datei: {path}",
        "err_load_failed": "Eure Daten lassen sich nicht öffnen. Prüft, ob ihr die Datei lesen "
                           "und ändern dürft: {path}",
        # Alle fragen (Konsent)
        "method_title": "Wie wollt ihr entscheiden?",
        "m_stones": "Steine legen",
        "m_stones_help": "Ihr habt mehrere Ideen. Es gewinnt die Idee, die am wenigsten stört.",
        "m_consent": "Alle fragen",
        "m_consent_help": "Ihr habt einen Vorschlag, zum Beispiel eine Regel. Er gilt, wenn alle damit "
                          "leben können.",
        "proposal_label": "Euer Vorschlag",
        "c_status": "Schreibt einen Vorschlag auf. Danach fragt ihr alle.",
        "c_step2": "2 Alle fragen",
        "c_step3": "3 Ergebnis",
        "c_asked": "{x} von {y} gefragt",
        "c_question": "Kannst du damit leben?",
        "c_yes": "Ja, damit kann ich leben",
        "c_no": "Nein, weil …",
        "c_help": "Es muss nicht dein Liebling sein. Sag Nein, wenn es für dich wirklich nicht geht.",
        "c_reason": "Was stört dich daran?",
        "c_ok": "Alle können damit leben!",
        "c_not_yet": "Noch nicht alle können damit leben.",
        "c_objection": "{name}: {reason}",
        "c_change": "Wie könnt ihr den Vorschlag ändern, damit es für alle geht?",
        "c_again": "Noch einmal fragen",
        "c_change_answer": "Antwort ändern",
        "c_to_idea": "Zurück zum Vorschlag",
        "c_to_stones": "Zurück zum Ergebnis",
        "c_ask_stop": "Dann werden die Antworten gelöscht. Trotzdem zurück?",
        "c_ask_stop_yes": "Ja, zurück",
        "c_ask_leave": "{name} ist doch nicht dabei. Die Antwort von {name} wird gelöscht.",
        "c_before": "Das hattet ihr vorher überlegt",
        "c_ask_all": "Können alle damit leben?",
        "phase_consent": "Ihr fragt gerade alle: {x} von {y} gefragt.",
        "phase_consent_no": "Jemand hat Nein gesagt. Passt den Vorschlag an.",
        "review_label": "Wann schaut ihr noch einmal, ob es passt?",
        "review_0": "Gar nicht",
        "review_7": "In 1 Woche",
        "review_28": "In 4 Wochen",
        "review_90": "In 3 Monaten",
        "review_due": "Passt das noch für alle?",
        "review_ok": "Passt noch",
        "review_new": "Neu besprechen",
        "review_on": "Ihr schaut noch einmal: {day}. {month} {year}",
        "err_one_proposal": "Zum Fragen braucht ihr genau einen Vorschlag. Löscht die anderen oder legt Steine.",
        "err_reason_empty": "Bitte schreib auf, was dich stört.",
        "err_not_asking": "Ihr fragt gerade nicht.",
        "err_not_winner": "Fragen könnt ihr nur nach der Idee, die gewonnen hat.",
        "err_no_objections": "Niemand hat Nein gesagt.",
        "err_objections_open": "Noch nicht alle können damit leben.",
        "err_consent_fixed": "Alle haben Ja gesagt. Die Zahlen bleiben jetzt so.",
    },
    "en": {
        "null": "Everything stays as it is",
        "months": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec",
        "date": "{day} {month} {year}, {time}",
        "nav_home": "Decisions", "nav_archive": "Archive", "nav_family": "Family",
        "nav_settings": "Settings",
        "add": "Add", "edit": "Change", "delete": "Delete", "save": "Save",
        "cancel": "Cancel", "back": "Back", "done": "Done", "continue": "Continue",
        "quit": "Quit",
        "new_decision": "New decision", "home_title": "What do you want to decide?",
        "home_open": "Still open", "home_empty": "Nothing is open right now.",
        "no_question": "(No question yet)", "phase_collect": "You are still collecting ideas.",
        "phase_rate": "You are rating: {x} of {y} rated.",
        "phase_result": "Everyone is done. Have a look at the result.",
        "ask_delete": "Delete “{question}”? You cannot undo this.",
        "round": "Round {n}", "see_previous": "See the last round",
        "step1": "1 Suggest", "step2": "2 Rate", "step3": "3 Result",
        "status_collect": "You are collecting ideas.",
        "st_done": "Done:", "st_turn": "Now:", "st_open": "Still missing:",
        "rated": "{x} of {y} rated",
        "question_label": "What is it about?", "ideas_label": "Your ideas",
        "ideas_rule": "Only write down ideas that can really happen.",
        "ideas_many": "It is quicker with fewer ideas.",
        "null_note": "Is always included.", "by": "From {name}",
        "present_label": "Who is here?", "present_help": "Tap anyone who is away.",
        "is_here": "is here", "not_here": "not here",
        "more": "More options", "less": "Fewer options",
        "next_desc": "More about the next idea", "next_author": "Whose idea is the next one?",
        "edit_title": "Idea", "edit_desc": "More about it", "edit_author": "Whose idea?",
        "everyone": "Everyone's",
        "scale_label": "How do you want to rate?", "scale_quick": "Quick: 0 to 2",
        "scale_exact": "Exact: 0 to 10",
        "vis_label": "When do you see the numbers?", "vis_hidden": "When everyone is done",
        "vis_live": "Right away",
        "start": "Let's go",
        "turn": "Now it's {name}'s turn", "i_am": "I am {name}",
        "look_away": "Everyone else, please look away.",
        "turn_done": "{name} is already done. Change something?",
        "someone_else": "Is it someone else's turn?",
        "all_done": "Everyone is done!", "to_result": "See the result",
        "change_who": "Who wants to change something?", "is_done": "done", "is_open": "not done yet",
        "enter_all": "Enter all", "who_is_here": "Who is here?",
        "back_to_ideas": "Back to the ideas", "live_title": "How it looks right now",
        "ask_table": "You will see all numbers, even the secret ones. Go on?",
        "ask_table_yes": "Yes, show them",
        "ask_leave": "{name} can't take part after all. The ratings from {name} will be deleted.",
        "ask_leave_yes": "Yes, delete",
        "people_help": "Tap who is joining or has to leave.",
        "how_much": "How much does this bother you?", "idea_n": "Idea {i} of {n}",
        "q0": "Fine with me", "q1": "Bothers me a bit", "q2": "I really don't want this",
        "no_stone": "no stone",
        "e0": "0 = doesn't bother me", "e10": "10 = no way",
        "exact_help": "Tap a number. With keys: press a number, then Enter.",
        "quick_help": "Tap what fits. With keys: 0, 1 or 2.",
        "so_far": "Chosen so far: {v}",
        "review": "{name}, is this right?",
        "winner_line": "{title} bothers us the least.",
        "tie_line": "Equally good! Talk about which one you pick.",
        "null_line": "Everything stays as it is. Maybe you can still find a better idea?",
        "wins": "Wins",
        "heap_line": "The smallest pile wins.",
        "heap_help": "Each stone means: this bothers someone.",
        "bar_line": "The shortest bar wins.",
        "bar_help": "The longer the bar, the more it bothers you.",
        "heaps_plain": "How much it bothered you", "nobody": "Bothers nobody",
        "ask_title": "Ask about this",
        "ask_line": "{name} really doesn't want {title}. What would have to change to make it "
                    "okay for {name}?",
        "ask_null": "{name} really doesn't want everything to stay as it is. What would have to "
                    "change to make it okay for {name}?",
        "ask_none": "Nothing to ask here. Nobody is really against anything.",
        "ask_from": "You ask about every number from {n} up.",
        "all_ratings": "All ratings", "sum": "Total", "rank": "Rank",
        "not_voted": "did not vote",
        "accept": "Let's do it", "improve": "Improve the ideas",
        "change_rating": "Change a rating", "saved_archive": "Got it! You can find it in the archive.",
        "saved": "Saved.",
        "table_title": "Enter all numbers",
        "table_help": "Numbers from 0 to {max}. Empty boxes change nothing.",
        "ask_unsaved": "What you entered is not saved yet. Leave anyway?",
        "ask_unsaved_yes": "Yes, discard",
        "archive_title": "What you decided", "archive_empty": "Nothing here yet.",
        "show": "Open", "more_entries": "Show older ones", "newer_entries": "Show newer ones", "result_was": "Result: {titles}",
        "continued": "Continued in a new round",
        "continued_note": "You continued this round. That is why there is no winner here.",
        "correct": "Correct", "correct_title": "Correct the numbers",
        "log_title": "What was corrected", "log_line": "{date}: {name} on {title}: {old} → {new}",
        "corrected": "Corrected. The result has been worked out again.",
        "nothing_changed": "Nothing has changed.",
        "family_title": "Your family", "family_first": "Who is in your family?",
        "family_need": "You need at least 2 people.", "name_label": "Name",
        "color_label": "Colour", "color_taken": "{name} already has this colour.",
        "ask_person": "Delete {name}?",
        "set_title": "Settings", "set_language": "Language",
        "set_scale": "How you usually rate",
        "set_threshold": "Threshold for “Exact”: from this number up, you ask about it",
        "set_vis": "When do you see the numbers?",
        "recovered": "The saved data was damaged. You are starting fresh. "
                     "The old file is here: {path}",
        "too_long": "No more than {max} characters fit.",
        "table_bad": "Please check: {cells}. Only numbers from 0 to {max} are allowed. "
                     "Nothing was saved.",
        "cell": "{name} on {title}", "and_more": "and {n} more",
        "err_unexpected": "Sorry, that did not work. Your data is still there.",
        "err_profile_name_empty": "Please enter a name.",
        "err_profile_name_taken": "The name {name} already exists.",
        "err_profile_name_too_long": "The name is too long. At most {max} characters.",
        "err_profile_color_invalid": "Please pick a colour.",
        "err_too_many_profiles": "No more than {max} people are possible.",
        "err_profile_unknown": "This person no longer exists.",
        "err_profile_in_use": "{name} is part of a decision and cannot be deleted.",
        "err_setting_invalid": "This setting is not possible.",
        "err_decision_unknown": "This decision no longer exists.",
        "err_question_empty": "First write down what it is about.",
        "err_question_too_long": "The question is too long. At most {max} characters.",
        "err_proposal_title_empty": "Please write down an idea.",
        "err_proposal_title_too_long": "The idea is too long. At most {max} characters.",
        "err_proposal_title_taken": "“{title}” is already there.",
        "err_description_too_long": "The text is too long. At most {max} characters.",
        "err_proposal_unknown": "This idea no longer exists.",
        "err_null_protected": "“Everything stays as it is” is always included.",
        "err_not_collecting": "The ideas are fixed now.",
        "err_not_rating": "You are still collecting ideas.",
        "err_no_own_proposal": "Write down at least one idea.",
        "err_too_few_present": "At least {min} people must be here. Add someone first.",
        "err_last_person": "One person has to stay. Add someone first.",
        "err_already_rated": "Someone has already rated. The ideas are fixed now.",
        "err_scale_locked": "Someone has already rated. This stays as it is now.",
        "err_visibility_locked": "Someone has already rated. This stays as it is now.",
        "err_person_not_present": "This person is not here.",
        "err_person_has_ratings": "{name} has already rated.",
        "err_rating_invalid": "Only numbers from 0 to {max} are allowed.",
        "err_not_complete": "Not everyone is done yet.",
        "err_round_continued": "You continued this round. You can only look at it.",
        "err_save_failed": "Saving did not work. Is the disk full? File: {path}",
        "err_load_failed": "Your data cannot be opened. Check whether you may read and "
                           "change the file: {path}",
        # Ask everyone (consent)
        "method_title": "How do you want to decide?",
        "m_stones": "Put down stones",
        "m_stones_help": "You have several ideas. The idea that bothers you the least wins.",
        "m_consent": "Ask everyone",
        "m_consent_help": "You have one proposal, for example a rule. It counts if everyone can live with it.",
        "proposal_label": "Your proposal",
        "c_status": "Write down one proposal. Then you ask everyone.",
        "c_step2": "2 Ask everyone",
        "c_step3": "3 Result",
        "c_asked": "{x} of {y} asked",
        "c_question": "Can you live with this?",
        "c_yes": "Yes, I can live with it",
        "c_no": "No, because …",
        "c_help": "It does not have to be your favorite. Say no if it really does not work for you.",
        "c_reason": "What bothers you about it?",
        "c_ok": "Everyone can live with it!",
        "c_not_yet": "Not everyone can live with it yet.",
        "c_objection": "{name}: {reason}",
        "c_change": "How can you change the proposal so that it works for everyone?",
        "c_again": "Ask again",
        "c_change_answer": "Change an answer",
        "c_to_idea": "Back to the proposal",
        "c_to_stones": "Back to the result",
        "c_ask_stop": "The answers will be deleted. Go back anyway?",
        "c_ask_stop_yes": "Yes, go back",
        "c_ask_leave": "{name} is not here after all. The answer from {name} will be deleted.",
        "c_before": "What you thought of before",
        "c_ask_all": "Can everyone live with it?",
        "phase_consent": "You are asking everyone: {x} of {y} asked.",
        "phase_consent_no": "Someone said no. Change the proposal.",
        "review_label": "When will you check again if it still works?",
        "review_0": "Not at all",
        "review_7": "In 1 week",
        "review_28": "In 4 weeks",
        "review_90": "In 3 months",
        "review_due": "Does this still work for everyone?",
        "review_ok": "Still works",
        "review_new": "Talk about it again",
        "review_on": "You will check again: {day} {month} {year}",
        "err_one_proposal": "To ask everyone you need exactly one proposal. Delete the others or put down stones.",
        "err_reason_empty": "Please write down what bothers you.",
        "err_not_asking": "You are not asking right now.",
        "err_not_winner": "You can only ask about the idea that won.",
        "err_no_objections": "Nobody said no.",
        "err_objections_open": "Not everyone can live with it yet.",
        "err_consent_fixed": "Everyone said yes. The numbers stay as they are now.",
    },
}

# ---------------------------------------------------------------------------
# Farben und Schriften
# ---------------------------------------------------------------------------
BG, CARD, LINE = "#FBF3E4", "#FFFFFF", "#EADFC8"
BLUE, DARK, ORANGE = "#2D6CDF", "#1F4FA8", "#E8833A"
GREEN, YELLOW, RED = "#2E9E5B", "#F2B233", "#D64545"
INK = "#1F1B16"             # normale Schrift
MUTED = "#686256"           # #8A8378, abgedunkelt auf mindestens 4,5:1
PALE_GREEN, PALE_RED = "#E7F4EB", "#FBE3E1"
PERSON_COLORS = ("#2D6CDF", "#E8833A", "#2E9E5B", "#7B4FB5", "#F2B233",
                 "#D64545", "#1E8C93", "#E58BB5", "#8B5E3C", "#4A5568")


def _rgb(color):
    return [int(color[i:i + 2], 16) for i in (1, 3, 5)]


def contrast(a, b):
    """Kontrastverhältnis zweier Farben nach WCAG."""
    def light(color):
        parts = [c / 255 for c in _rgb(color)]
        parts = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in parts]
        return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]
    x, y = sorted((light(a), light(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def ink_on(color):
    """Dunkle oder weiße Schrift, je nachdem, was besser lesbar ist."""
    return INK if contrast(INK, color) >= contrast("#FFFFFF", color) else "#FFFFFF"


def value_color(scale, value):
    """Grün → Gelb → Rot über den ganzen Bereich der Skala."""
    part = 2 * value / SCALES[scale]
    start, end = (GREEN, YELLOW) if part <= 1 else (YELLOW, RED)
    part = part if part <= 1 else part - 1
    return "#%02X%02X%02X" % tuple(
        round(a + (b - a) * part) for a, b in zip(_rgb(start), _rgb(end)))


_fonts = {}


def font(size, bold=False):
    """Schrift in Punkt; je Fenster nur einmal angelegt."""
    if (size, bold) not in _fonts:
        family = tkfont.nametofont("TkDefaultFont").actual("family")
        _fonts[size, bold] = tkfont.Font(family=family, size=size,
                                         weight="bold" if bold else "normal")
    return _fonts[size, bold]


def elide(fnt, text, width):
    """Kürzt mit Auslassungszeichen, bis der Text in `width` Pixel passt."""
    if fnt.measure(text) <= width:
        return text
    while text and fnt.measure(text + "…") > width:
        text = text[:-1]
    return text.rstrip() + "…"


# ---------------------------------------------------------------------------
# Bausteine
# ---------------------------------------------------------------------------
class Txt(tk.Label):
    """Text, der bei jeder Breite umbricht, oder fest ab `wrap` Pixeln."""

    def __init__(self, master, text, size=14, bold=False, fg=INK, wrap=None, **kw):
        kw.setdefault("bg", master.cget("bg"))
        kw.setdefault("justify", "left")
        kw.setdefault("anchor", "w")
        super().__init__(master, text=text, font=font(size, bold), fg=fg, bd=0, padx=0, pady=0,
                         highlightthickness=0, **kw)
        if wrap:
            self.configure(wraplength=wrap)
        else:
            self.bind("<Configure>", self._fit)

    def _fit(self, event):
        if int(str(self.cget("wraplength"))) != event.width:
            self.configure(wraplength=event.width)


class Field(tk.Entry):
    """Eingabefeld mit festen Farben (auch im Dark Mode) und sichtbarem Fokus."""

    def __init__(self, master, var, size=16, **kw):
        # Mindestens 44 Pixel hoch; wie hoch die Schrift ist, hängt von System und Tk ab
        pad = max(6, (45 - font(size).metrics("linespace")) // 2)
        super().__init__(
            master, textvariable=var, font=font(size), bg=CARD, fg=INK, insertbackground=INK,
            insertwidth=2, selectbackground=BLUE, selectforeground="#FFFFFF", relief="flat", bd=pad,
            disabledbackground=CARD, disabledforeground=MUTED, readonlybackground=CARD,
            highlightthickness=2, highlightbackground="#B9AC90", highlightcolor=BLUE, **kw)


def round_rect(canvas, x0, y0, x1, y1, r, **kw):
    pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1, x1 - r, y1,
           x0 + r, y1, x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
    return canvas.create_polygon(pts, smooth=True, **kw)


class Btn(tk.Canvas):
    """Eigene Schaltfläche: farbig auf jedem System, umbrechend, gegen Doppelklick geschützt."""

    KINDS = {   # Fläche, Fläche unter der Maus, Schrift, Rand
        "primary": (BLUE, DARK, "#FFFFFF", None),
        "go": (GREEN, "#37AE67", INK, None),
        "selected": (DARK, DARK, "#FFFFFF", None),
        "second": (CARD, "#EAF1FD", DARK, "#9DB7E6"),
        "danger": (CARD, "#FDECEA", "#A32A2A", "#E0A19C"),
    }
    DOUBLE = 0.45                       # Sekunden, in denen ein zweiter Klick nicht zählt
    last_click = (0.0, -999, -999)      # Zeitpunkt und Ort des letzten Klicks, für alle gemeinsam

    def __init__(self, master, text, command, kind="second", size=14, bold=True, height=46,
                 width=None, pad=18, color=None):
        face, hover, ink, edge = self.KINDS[kind]
        if color:
            face, hover, ink = color, color, ink_on(color)
        self.text, self.command = text, command
        self.face, self.hover, self.ink, self.edge = face, hover, ink, edge
        self.font, self.pad, self.min_height = font(size, bold), pad, height
        self.over = self.pressed = False
        super().__init__(master, bg=master.cget("bg"), highlightthickness=0, bd=0, takefocus=0,
                         cursor="hand2", height=height,
                         width=width or self.font.measure(text) + 2 * pad + 2)
        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Enter>", lambda e: self._hover(True))
        self.bind("<Leave>", lambda e: self._hover(False))
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<ButtonRelease-1>", self._release)

    # -- Zeichnen
    def dimensions(self):
        """Tatsächliche Größe; vor dem Anzeigen die gewünschte."""
        w, h = self.winfo_width(), self.winfo_height()
        return (w, h) if w > 1 else (self.winfo_reqwidth(), self.winfo_reqheight())

    def draw(self):
        self.delete("all")
        w, h = self.dimensions()
        round_rect(self, 1, 1, w - 2, h - 2, 14, fill=self.hover if self.over else self.face,
                   outline=self.edge or "")
        self.content(w, h)

    def content(self, w, h):
        item = self.create_text(w / 2, h / 2, text=self.text, font=self.font, fill=self.ink,
                                width=max(40, w - 2 * self.pad + 4), justify="center")
        box = self.bbox(item)
        need = max(self.min_height, box[3] - box[1] + 16)
        if need != int(float(str(self.cget("height")))):
            self.configure(height=need)

    # -- Klicks
    def _hover(self, over):
        self.over = over
        self.draw()

    def _press(self, event):
        self.pressed = not self._is_double(event)

    def _is_double(self, event):
        when, x, y = Btn.last_click
        return (time.monotonic() - when < self.DOUBLE
                and abs(self.winfo_rootx() + event.x - x) < 16
                and abs(self.winfo_rooty() + event.y - y) < 16)

    def _release(self, event):
        w, h = self.dimensions()
        inside = 0 <= event.x < w and 0 <= event.y < h
        if not (self.pressed and inside):
            return
        self.pressed = False
        x, y = self.winfo_rootx() + event.x, self.winfo_rooty() + event.y
        Btn.last_click = (time.monotonic(), x, y)
        try:
            self.command()
        finally:
            # Erst ab jetzt ist die neue Ansicht zu sehen; ab hier läuft die Sperre.
            Btn.last_click = (time.monotonic(), x, y)


def draw_avatar(canvas, x, y, d, color, letters, here=True):
    """Kreis mit Kürzel; Abwesende nur als gestrichelter Umriss."""
    if here:
        canvas.create_oval(x + 1, y + 1, x + d - 2, y + d - 2, fill=color, outline=INK)
    else:
        canvas.create_oval(x + 1, y + 1, x + d - 2, y + d - 2, fill=CARD, outline=MUTED, dash=(4, 3))
    size = 14 if d < 60 else 30
    canvas.create_text(x + d / 2, y + d / 2, text=letters, font=font(size, True),
                       fill=ink_on(color) if here else MUTED)


class Avatar(tk.Canvas):
    def __init__(self, master, person, letters, d=36):
        super().__init__(master, width=d, height=d, bg=master.cget("bg"), highlightthickness=0, bd=0)
        draw_avatar(self, 0, 0, d, person["color"], letters)


class PersonBtn(Btn):
    """Antippbare Person: Avatar, Name und ein Wort zum Zustand."""

    def __init__(self, master, person, letters, note, command, active=True, mark="", width=190):
        self.person, self.letters, self.note = person, letters, note
        self.active, self.mark = active, mark
        super().__init__(master, person["name"], command, height=62, width=width, bold=active)
        if not active:
            self.face, self.edge, self.ink = "#F4EDDD", LINE, MUTED

    def content(self, w, h):
        draw_avatar(self, 8, (h - 40) / 2, 40, self.person["color"], self.letters, self.active)
        room = w - 56 - 8
        self.create_text(56, h / 2 - 12, anchor="w", fill=self.ink, font=self.font,
                         text=elide(self.font, self.text, room))
        note = (self.mark + " " if self.mark else "") + self.note
        self.create_text(56, h / 2 + 12, anchor="w", fill=MUTED, font=font(14),
                         text=elide(font(14), note, room))


class ColorBtn(Btn):
    """Farbfeld; vergebene Farben zeigen das Kürzel der Person."""

    def __init__(self, master, color, command, chosen, owner=""):
        self.chosen, self.owner = chosen, owner
        super().__init__(master, color, command, height=52, width=52, color=color)

    def draw(self):
        self.delete("all")
        w, h = self.dimensions()
        if self.chosen:
            self.create_oval(1, 1, w - 2, h - 2, outline=INK, width=3)
        r = 7 if not self.owner else 11
        self.create_oval(r, r, w - r - 1, h - r - 1, fill=self.face, outline=INK if self.chosen else "")
        self.create_text(w / 2, h / 2, text="✓" if self.chosen else self.owner,
                         font=font(14, True), fill=self.ink)


def draw_stone(canvas, x, y, w, h, color, letters=""):
    canvas.create_oval(x, y, x + w, y + h, fill=color, outline=INK, width=1.5)
    if letters:
        canvas.create_text(x + w / 2, y + h / 2, text=letters, font=font(14, True), fill=ink_on(color))


class QuickBtn(Btn):
    """Bewertungsknopf „Schnell“: Zahl, Steine und Worte."""

    def __init__(self, master, value, text, no_stone, command, chosen):
        self.value, self.no_stone, self.chosen = value, no_stone, chosen
        super().__init__(master, text, command, size=18, height=176, width=200,
                         color=value_color("quick", value))

    def content(self, w, h):
        self.create_text(w / 2, 32, text=str(self.value) + (" ✓" if self.chosen else ""),
                         font=font(26, True), fill=self.ink)
        if self.value:
            left = w / 2 - (self.value * 54 - 8) / 2
            for i in range(self.value):
                draw_stone(self, left + i * 54, 62, 46, 32, CARD)
        else:
            self.create_text(w / 2, 78, text=self.no_stone, font=font(14), fill=self.ink)
        self.create_text(w / 2, 138, text=self.text, font=self.font, fill=self.ink, width=w - 20,
                         justify="center")
        if self.chosen:
            round_rect(self, 5, 5, w - 6, h - 6, 12, fill="", outline=self.ink, width=3)


class ExactBtn(Btn):
    """Bewertungsknopf „Genau“: eine Zahl von 0 bis 10."""

    def __init__(self, master, value, command, chosen):
        self.chosen = self.selected = False
        super().__init__(master, str(value), command, size=22, height=96, width=60, pad=4,
                         color=value_color("exact", value))
        self.chosen = chosen

    def content(self, w, h):
        self.create_text(w / 2, h / 2 - 6, text=self.text, font=self.font, fill=self.ink)
        if self.chosen:
            self.create_text(w / 2, h - 18, text="✓", font=font(14, True), fill=self.ink)
        if self.selected:
            round_rect(self, 5, 5, w - 6, h - 6, 12, fill="", outline=self.ink, width=4)

    def select(self, on):
        self.selected = on
        self.draw()


class Flow(tk.Frame):
    """Legt Kinder nebeneinander und bricht in neue Zeilen um."""

    def __init__(self, master, gap=8):
        super().__init__(master, bg=master.cget("bg"), height=1)
        self.gap = gap
        self.bind("<Configure>", self._place)

    def _place(self, event=None):
        x = y = line = 0
        for child in self.winfo_children():
            w, h = child.winfo_reqwidth(), child.winfo_reqheight()
            if x and x + w > self.winfo_width():
                x, y, line = 0, y + line + self.gap, 0
            child.place(x=x, y=y, width=w, height=h)
            x, line = x + w + self.gap, max(line, h)
        if y + line > 0 and y + line != self.winfo_reqheight():
            self.configure(height=y + line)


class Scroll(tk.Frame):
    """Senkrecht rollbarer Bereich mit begrenzter, mittiger Inhaltsbreite."""

    MAX_WIDTH = 1140
    BAR = 16                            # fester Platz, damit der Inhalt nicht springt

    def __init__(self, master):
        super().__init__(master, bg=BG)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0, bd=0, takefocus=0)
        self.bar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview, takefocus=0,
                                bg=LINE, troughcolor=BG, activebackground="#CFC2A4", relief="flat",
                                bd=0, highlightthickness=0)
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, minsize=self.BAR)
        self.rowconfigure(0, weight=1)
        self.inner = tk.Frame(self.canvas, bg=BG)
        # Gleich die richtige Breite: Sonst macht ein langer Text die Seite anfangs breiter als das Fenster
        width = max(200, min(master.winfo_width() - self.BAR - 24, self.MAX_WIDTH))
        self.item = self.canvas.create_window(0, 0, window=self.inner, anchor="nw", width=width)
        self.canvas.bind("<Configure>", self._resize)
        self.inner.bind("<Configure>", self._update)

    def _resize(self, event):
        width = min(event.width - 24, self.MAX_WIDTH)
        self.canvas.itemconfigure(self.item, width=width)
        self.canvas.coords(self.item, (event.width - width + self.BAR) // 2, 0)
        self._update()

    def _update(self, event=None):
        height = self.inner.winfo_reqheight()
        self.canvas.configure(scrollregion=(0, 0, 1, max(height, self.canvas.winfo_height())))
        if self.scrollable():
            self.bar.grid(row=0, column=1, sticky="ns")
        else:
            self.bar.grid_remove()

    def scrollable(self):
        return self.inner.winfo_reqheight() > self.canvas.winfo_height()

    def by_pixels(self, pixels):
        if self.scrollable():
            total = max(1, self.inner.winfo_reqheight())
            self.canvas.yview_moveto(self.canvas.yview()[0] + pixels / total)

    def see(self, widget):
        """Rollt so weit, dass `widget` ganz zu sehen ist."""
        self.update_idletasks()
        top = widget.winfo_rooty() - self.canvas.winfo_rooty()
        bottom = top + widget.winfo_height() - self.canvas.winfo_height()
        if top < 8:
            self.by_pixels(top - 8)
        elif bottom > -8:
            self.by_pixels(bottom + 8)


# ---------------------------------------------------------------------------
# Anwendung
# ---------------------------------------------------------------------------
class App:
    """Ein Fenster, eine Ansicht zur Zeit.

    `show` wechselt die Ansicht, `refresh` zeichnet dieselbe neu. Was dabei erhalten
    bleiben soll (halb getippte Texte, aufgeklappte Bereiche), steht in `self.z`.
    """

    def __init__(self, path=None):
        self.root = tk.Tk()
        _fonts.clear()
        self.root.title("SK-Familie")
        self.root.configure(bg=BG)
        width = max(1024, min(1160, self.root.winfo_screenwidth() - 80))
        height = max(700, min(820, self.root.winfo_screenheight() - 120))
        self.root.geometry("%dx%d+%d+%d" % (
            width, height, max(0, (self.root.winfo_screenwidth() - width) // 2),
            max(0, (self.root.winfo_screenheight() - height) // 3)))
        self.root.minsize(1024, 700)
        self.root.report_callback_exception = self.on_exception
        self.root.protocol("WM_DELETE_WINDOW", self.quit)

        self.view, self.args, self.z = None, {}, {}
        self.keys = self.leave = self.dirty = self.overlay = self.scroll = None
        self.key_down, self.key_up = {}, {}
        self.x11 = self.root.tk.call("tk", "windowingsystem") == "x11"
        self.aqua = self.root.tk.call("tk", "windowingsystem") == "aqua"
        if self.aqua:
            self.root.createcommand("::tk::mac::Quit", self.quit)

        self.bar = tk.Frame(self.root, bg=CARD)
        self.bar.pack(fill="x")
        tk.Frame(self.root, bg=LINE, height=2).pack(fill="x")
        self.hint_box = tk.Frame(self.root, bg=BG)
        self.hint_box.pack(fill="x")
        self.body = tk.Frame(self.root, bg=BG)
        self.body.pack(fill="both", expand=True)

        self.root.bind("<KeyPress>", self.on_key)
        self.root.bind("<KeyRelease>", self.on_key_release)
        self.root.bind_all("<MouseWheel>", self.on_wheel)
        if self.x11:
            self.root.bind_all("<Button-4>", lambda e: self.wheel(-1))
            self.root.bind_all("<Button-5>", lambda e: self.wheel(1))
        try:                            # Trackpad unter macOS ab Tk 9
            self.root.bind_all("<TouchpadScroll>", self.on_touchpad)
        except tk.TclError:
            pass

        self.lang = "de"
        try:
            self.store = Store(path, reserved_titles=[TEXTE[k]["null"] for k in TEXTE])
        except SKError as error:
            self.store = None
            self.show(self.v_fatal, error=error)
            return
        self.lang = self.store.settings()["language"]
        self.show(self.v_home)
        if self.store.recovered:
            self.hint(self.t("recovered", path=self.store.recovered), bad=True)

    # ---- Texte -----------------------------------------------------------
    def t(self, key, /, **values):
        text = TEXTE[self.lang][key]
        return text.format(**values) if values else text

    def error_text(self, error):
        return self.t("err_" + error.code, **error.details)

    def title_of(self, item):
        """Titel eines Vorschlags; die Null-Lösung in der aktiven Sprache."""
        return self.t("null") if item["null"] else item["title"]

    def date(self, iso):
        day, clock = iso.split("T")
        year, month, day = day.split("-")
        return self.t("date", day=int(day), month=self.t("months").split()[int(month) - 1],
                      year=year, time=clock[:5])

    # ---- Ansichten wechseln ----------------------------------------------
    def show(self, view, **args):
        self.view, self.args, self.z = view, args, {}
        self.render()

    def refresh(self):
        """Zeichnet dieselbe Ansicht neu und behält Rollposition und Eingaben."""
        top = self.scroll.canvas.yview()[0] if self.scroll else 0
        self.render()
        if self.scroll and top:
            self.root.update_idletasks()
            self.scroll.canvas.yview_moveto(top)

    def render(self):
        self.keys = self.leave = self.dirty = self.scroll = None
        self.close_overlay()
        self.hint(None)
        for child in self.body.winfo_children():
            child.destroy()
        self.root.focus_set()
        self.draw_bar()
        self.header = tk.Frame(self.body, bg=BG)
        self.header.pack(fill="x", padx=24)
        self.footer = tk.Frame(self.body, bg=BG)
        self.footer.pack(side="bottom", fill="x", padx=24)
        self.scroll = Scroll(self.body)
        self.scroll.pack(fill="both", expand=True)
        self.page = tk.Frame(self.scroll.inner, bg=BG)
        self.page.pack(fill="both", expand=True, padx=4, pady=(8, 16))
        self.view(**self.args)

    def go(self, view, **args):
        """Wechsel über die Leiste oder „Zurück“; sichert vorher oder fragt nach."""
        self.leaving(lambda: self.show(view, **args))

    def leaving(self, action):
        """Führt `action` aus, sobald nichts Ungesichertes mehr verloren gehen kann."""
        self.last_error = ""
        if self.leave and not self.leave() or self.dirty and self.dirty():
            self.ask((self.last_error + " " + self.t("ask_unsaved")).strip(),
                     self.t("ask_unsaved_yes"), action)
        else:
            action()

    def quit(self):
        self.leaving(self.root.destroy)

    def open_decision(self, did):
        """Springt an die Stelle, an der die Entscheidung gerade steht."""
        phase = self.store.decision(did)["phase"]
        if phase == "collect":
            self.show(self.v_collect, did=did)
        elif phase == "consent":
            complete = self.store.consent_progress(did)["complete"]
            self.show(self.v_agreed if complete else self.v_consent, did=did)
        elif self.store.progress(did)["complete"]:
            self.show(self.v_result, did=did)
        else:
            self.show(self.v_hub, did=did)

    def draw_bar(self):
        for child in self.bar.winfo_children():
            child.destroy()
        if not self.store:
            return
        section = {self.v_archive: "nav_archive", self.v_archived: "nav_archive",
                   self.v_correct: "nav_archive", self.v_family: "nav_family",
                   self.v_settings: "nav_settings"}.get(self.view, "nav_home")
        for key, view in (("nav_home", self.v_home), ("nav_archive", self.v_archive),
                          ("nav_family", self.v_family), ("nav_settings", self.v_settings)):
            self.flat(self.bar, self.t(key), lambda v=view: self.go(v), key == section).pack(
                side="left", padx=(6, 0), pady=4)
        for code in ("en", "de"):
            self.flat(self.bar, code.upper(), lambda c=code: self.set_language(c),
                      code == self.lang, pad=12).pack(side="right", padx=(0, 6), pady=4)

    @staticmethod
    def flat(master, text, command, active, pad=16):
        button = Btn(master, text, command, kind="selected" if active else "second", pad=pad)
        if not active:
            button.edge = None
        return button

    def set_language(self, code):
        if self.do(self.store.update_settings, language=code):
            self.lang = code
            self.refresh()

    # ---- Hinweise und Rückfragen -----------------------------------------
    def hint(self, text, bad=False):
        """Meldung unter der Leiste; bleibt bis zum nächsten Schritt stehen."""
        for child in self.hint_box.winfo_children():
            child.destroy()
        if not text:
            self.hint_box.configure(height=1)
            return
        box = tk.Frame(self.hint_box, bg=PALE_RED if bad else PALE_GREEN)
        box.pack(fill="x")
        tk.Frame(box, bg=RED if bad else GREEN, width=8).pack(side="left", fill="y")
        Txt(box, "!" if bad else "✓", 18, True).pack(side="left", padx=(16, 12))
        Txt(box, text, 14, True).pack(side="left", fill="x", expand=True, pady=10, padx=(0, 16))

    def do(self, action, *args, **kwargs):
        """Führt eine Änderung aus. Fachliche Fehler werden zum Hinweis, Ergebnis ist dann False."""
        try:
            action(*args, **kwargs)
            return True
        except SKError as error:
            self.last_error = self.error_text(error)
            self.hint(self.last_error, bad=True)
            return False

    def on_exception(self, kind, error, trace):
        traceback.print_exception(kind, error, trace)
        try:
            self.hint(self.error_text(error) if isinstance(error, SKError)
                      else self.t("err_unexpected"), bad=True)
        except tk.TclError:
            pass                        # Fenster ist schon zu

    def ask(self, text, yes, action, danger=True):
        """Rückfrage über dem ganzen Fenster."""
        self.close_overlay()
        self.overlay = tk.Frame(self.root, bg="#D8CDB4")
        self.overlay.place(x=0, y=0, relwidth=1, relheight=1)
        card = self.card(self.overlay)
        card.master.pack_forget()
        card.master.place(relx=0.5, rely=0.42, anchor="center", width=680)
        Txt(card, text, 20, True).pack(fill="x", pady=(8, 24))
        row = tk.Frame(card, bg=CARD)
        row.pack(fill="x")

        def confirm():
            self.close_overlay()
            action()
        Btn(row, yes, confirm, kind="danger" if danger else "primary", height=56).pack(side="right")
        Btn(row, self.t("cancel"), self.close_overlay, height=56).pack(side="right", padx=12)
        self.focus_before = self.root.focus_get()
        self.overlay.focus_set()
        self.overlay.bind("<Tab>", lambda e: "break")

    def close_overlay(self):
        if self.overlay:
            self.overlay.destroy()
            self.overlay = None
            if self.focus_before and self.focus_before.winfo_exists():
                self.focus_before.focus_set()

    # ---- Tastatur und Mausrad --------------------------------------------
    def on_key(self, event):
        now = time.monotonic()
        name = event.keysym
        # Eine gehaltene Taste zählt nur einmal. Unter X11 meldet die Wiederholung
        # jedes Mal ein Loslassen, dem sofort das nächste Drücken folgt.
        held = now - self.key_down.get(name, -9) < 2
        if self.x11 and now - self.key_up.get(name, -9) < 0.02:
            held = True
        self.key_down[name] = now
        if self.overlay:
            if name == "Escape":
                self.close_overlay()
            return
        if isinstance(self.root.focus_get(), tk.Entry) or held or not self.keys:
            return
        if event.state & 0x4 or (self.aqua and event.state & 0x8):
            return                      # Strg oder Cmd gedrückt
        self.keys(event)

    def on_key_release(self, event):
        self.key_down.pop(event.keysym, None)
        self.key_up[event.keysym] = time.monotonic()

    def on_wheel(self, event):
        self.wheel(-1 if event.delta > 0 else 1)

    def wheel(self, direction):
        if self.scroll and not self.overlay:
            self.scroll.by_pixels(direction * (18 if self.aqua else 60))

    def on_touchpad(self, event):
        # Tk packt beide Richtungen in eine Zahl; die unteren 16 Bit sind senkrecht.
        down = event.delta & 0xFFFF
        down = down - 0x10000 if down > 0x7FFF else down
        if self.scroll and not self.overlay:
            self.scroll.by_pixels(-down)

    # ---- Bausteine für Ansichten -----------------------------------------
    @staticmethod
    def card(master, bg=CARD, edge=LINE, **pack):
        """Weiße Karte; zurück kommt die Fläche für den Inhalt."""
        outer = tk.Frame(master, bg=bg, highlightthickness=2, highlightbackground=edge,
                         highlightcolor=edge)
        outer.pack(**dict(dict(fill="x", pady=(0, 12)), **pack))
        inner = tk.Frame(outer, bg=bg)
        inner.pack(fill="both", expand=True, padx=16, pady=12)
        return inner

    def var(self, key, start="", limit=None):
        """Textvariable, deren Inhalt ein Neuzeichnen übersteht."""
        var = tk.StringVar(self.root, self.z.setdefault(key, start))
        state = self.z

        def changed(*_):
            text = var.get()
            if limit and len(text) > limit:
                # Während der Verfolgung ruft Tk uns nicht noch einmal auf, also hier merken
                text = text[:limit]
                var.set(text)
                self.hint(self.t("too_long", max=limit), bad=True)
            state[key] = text
        var.trace_add("write", changed)
        return var

    def segments(self, master, options, current, command):
        """Auswahl aus wenigen Möglichkeiten; die gewählte trägt einen Haken."""
        flow = Flow(master)
        flow.pack(fill="x", pady=(4, 12))
        for value, label in options:
            chosen = value == current
            Btn(flow, ("✓ " if chosen else "") + label, lambda v=value: command(v),
                kind="selected" if chosen else "second", pad=14)
        return flow

    def stepper(self, active, status, consent=False):
        """Wegweiser und Statuszeile. `status` ist ein Text oder der Fortschritt mit `turn`."""
        row = tk.Frame(self.header, bg=BG)
        row.pack(fill="x", pady=(8, 2))
        for step in (1, 2, 3):
            if step > 1:
                Txt(row, "→", 16, True, MUTED).pack(side="left", padx=8)
            on = step == active
            key = "%sstep%d" % ("c_" if consent and step > 1 else "", step)
            tk.Label(row, text=self.t(key), font=font(14, True), bd=0, padx=14, pady=4,
                     bg=DARK if on else BG, fg="#FFFFFF" if on else MUTED).pack(side="left")
        line = tk.Frame(self.header, bg=BG)
        line.pack(fill="x", pady=(2, 6))
        if isinstance(status, str):
            Txt(line, status, 14, fg=MUTED).pack(side="left")
            return
        progress, turn = status
        people = {p["id"]: p for p in self.store.profiles()}
        letters = initials(list(people.values()))
        Txt(line, self.t("c_asked" if consent else "rated", x=progress["rated"], y=progress["total"]), 14, True).pack(side="right")
        missing = [p for p in progress["open"] if p != turn]
        for key, ids in (("st_done", [p for p in progress["done"] if p != turn]),
                         ("st_turn", [turn] if turn else []), ("st_open", missing)):
            if ids:
                Txt(line, self.t(key), 14, fg=MUTED).pack(side="left", padx=(0, 6))
                for pid in ids:
                    Avatar(line, people[pid], letters[pid], 32).pack(side="left", padx=(0, 3))
                if key == "st_turn":
                    Txt(line, elide(font(14, True), people[turn]["name"], 130), 14, True).pack(
                        side="left", padx=(3, 0))
                tk.Frame(line, bg=BG, width=16).pack(side="left")

    def heading(self, text, size=26, **pack):
        label = Txt(self.page, text, size, True)
        label.pack(**dict(dict(fill="x", pady=(8, 12)), **pack))
        return label

    # ---- Start und Fehler ------------------------------------------------
    def v_fatal(self, error):
        self.heading(self.error_text(error), pady=(60, 24))
        Btn(self.page, self.t("quit"), self.root.destroy, kind="primary", height=60).pack(anchor="w")

    def v_home(self):
        if len(self.store.profiles()) < 2:
            self.view = self.v_family   # erster Start: gleich zu den Profilen
            self.draw_bar()
            self.v_family()
            return
        self.heading(self.t("home_title"))
        Btn(self.page, self.t("new_decision"), lambda: self.show(self.v_method), kind="primary",
            size=28, height=120).pack(fill="x", pady=(0, 24))
        for snapshot in self.store.due_reviews():
            self.review_card(snapshot)
        decisions = self.store.open_decisions()
        if not decisions:
            Txt(self.page, self.t("home_empty"), 14, fg=MUTED).pack(fill="x")
            return
        Txt(self.page, self.t("home_open"), 18, True).pack(fill="x", pady=(0, 8))
        for d in decisions:
            self.home_card(d)

    def review_card(self, snapshot):
        """Der Zeitpunkt zum Prüfen ist da: Passt die Abmachung noch?"""
        aid = snapshot["id"]
        card = self.card(self.page, PALE_GREEN, GREEN)
        Txt(card, self.t("review_due"), 14, True).pack(fill="x")
        Txt(card, snapshot["question"], 14).pack(fill="x", pady=(4, 0))
        Txt(card, snapshot["consent"]["text"], 22, True).pack(fill="x", pady=(0, 8))

        def fine():
            if self.do(self.store.clear_review, aid):
                self.refresh()
        row = tk.Frame(card, bg=PALE_GREEN)
        row.pack(fill="x")
        Btn(row, self.t("review_ok"), fine, kind="go").pack(side="right")
        Btn(row, self.t("review_new"), lambda: self.improve(aid)).pack(side="right", padx=12)

    def v_method(self):
        """Zuerst wählen: mehrere Ideen vergleichen oder einen Vorschlag abstimmen."""
        self.heading(self.t("method_title"))
        for method, kind in (("stones", "primary"), ("consent", "primary")):
            card = self.card(self.page)
            Btn(card, self.t("m_" + method), lambda m=method: self.show(self.v_collect, method=m), kind=kind,
                size=26, height=92).pack(fill="x", pady=(4, 8))
            Txt(card, self.t("m_%s_help" % method), 18).pack(fill="x")
        Btn(self.footer, "← " + self.t("back"), lambda: self.show(self.v_home), height=54).pack(
            side="left", pady=(8, 14))

    def home_card(self, d):
        did, asking = d["id"], d["phase"] == "consent"
        progress = (self.store.consent_progress if asking else self.store.progress)(did)
        question = d["question"] or self.t("no_question")
        card = self.card(self.page)
        card.columnconfigure(0, weight=1)
        info = tk.Frame(card, bg=CARD)
        info.grid(row=0, column=0, sticky="ew")
        Txt(info, question, 22, True).pack(fill="x")
        state = (self.t("phase_collect") if d["phase"] == "collect" else
                 self.t("phase_consent_no") if progress["complete"] and progress.get("objections") else
                 self.t("phase_result") if progress["complete"] else
                 self.t("phase_consent", x=progress["rated"], y=progress["total"]) if asking else
                 self.t("phase_rate", x=progress["rated"], y=progress["total"]))
        if d["round"] > 1:
            state = self.t("round", n=d["round"]) + " · " + state
        Txt(info, state, 14, fg=MUTED).pack(fill="x", pady=(2, 0))

        def delete():
            if self.do(self.store.delete_decision, did):
                self.refresh()
        Btn(card, self.t("delete"),
            lambda: self.ask(self.t("ask_delete", question=question), self.t("delete"), delete),
            kind="danger").grid(row=0, column=1, padx=12)
        Btn(card, self.t("continue"), lambda: self.open_decision(did), kind="primary").grid(
            row=0, column=2)

    # ---- 1 Vorschlagen ---------------------------------------------------
    def v_collect(self, did=None, method="stones"):
        d = self.store.decision(did) if did else None
        consent = self.consent_method()
        self.stepper(1, self.t("c_status") if consent else self.t("status_collect") + " " + self.t(
            "ideas_rule"), consent)
        self.page.columnconfigure(0, weight=1)
        self.page.columnconfigure(1, minsize=364)
        left, right = tk.Frame(self.page, bg=BG), tk.Frame(self.page, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 20))
        right.grid(row=0, column=1, sticky="nsew")

        if d and d["previous"]:
            row = tk.Frame(left, bg=BG)
            row.pack(fill="x", pady=(0, 6))
            Txt(row, self.t("round", n=d["round"]), 14, True).pack(side="left", padx=(0, 12))
            Btn(row, self.t("see_previous"), lambda: self.go(
                self.v_archived, aid=d["previous"], origin=did)).pack(side="left")

        Txt(left, self.t("question_label"), 14, True).pack(fill="x")
        question = self.var("question", d["question"] if d else "", MAX_QUESTION)
        self.question_field = Field(left, question, 22)
        self.question_field.pack(fill="x", pady=(2, 10))
        Txt(left, self.t("proposal_label" if consent else "ideas_label"), 14, True).pack(fill="x")
        holder = tk.Frame(left, bg=BG)
        holder.pack(fill="x", pady=(2, 0))
        self.idea_row = row = tk.Frame(holder, bg=BG)
        self.idea_field = Field(row, self.var("title", limit=MAX_CONSENT if consent else MAX_TITLE), 22)
        Btn(row, self.t("add"), self.add_idea, kind="primary", height=54).pack(side="right", padx=(10, 0))
        self.idea_field.pack(side="left", fill="x", expand=True)
        self.idea_box, self.option_box = tk.Frame(left, bg=BG), tk.Frame(left, bg=BG)
        self.idea_box.pack(fill="x")
        self.option_box.pack(fill="x")
        self.people_box = self.card(right)

        self.question_field.bind("<Return>", lambda e: self.save_question() and self.focus_idea())
        self.question_field.bind("<FocusOut>", lambda e: self.save_question())
        self.idea_field.bind("<Return>", lambda e: self.add_idea())
        for field in (self.question_field, self.idea_field):
            field.bind("<KP_Enter>", lambda e, f=field: f.event_generate("<Return>"))
        self.leave = self.save_all
        self.dirty = lambda: bool(clean_text(self.z.get("desc")))    # Beschreibung ohne Idee
        self.draw_ideas()
        self.draw_options()
        self.draw_present()
        Btn(self.footer, self.t("start"), self.start_rating, kind="primary", size=22, height=68,
            width=420).pack(pady=(8, 14))
        if question.get():
            self.focus_idea()
        else:
            self.question_field.focus_set()

    def consent_method(self):
        """Fragt diese Entscheidung alle nach einem Vorschlag, statt Steine zu legen?"""
        did = self.args.get("did")
        return (self.store.decision(did)["method"] if did else self.args.get("method")) == "consent"

    def focus_idea(self):
        """In das Ideenfeld, außer es ist weg, weil der eine Vorschlag schon dasteht."""
        (self.idea_field if self.idea_row.winfo_manager() else self.root).focus_set()

    def change(self, action):
        """Führt `action(did)` aus. Die Entscheidung entsteht erst mit der ersten gültigen Eingabe."""
        did = self.args.get("did")
        if did:
            return self.do(action, did)
        new = []
        method = self.args.get("method", "stones")

        def first(did):
            self.store.set_method(did, method)
            action(did)
        if not self.do(lambda: new.append(self.store.create_with(first))):
            return False
        self.args["did"] = new[0]
        return True

    def save_question(self):
        text = clean_text(self.z["question"])
        did = self.args.get("did")
        if not did and not text or did and self.store.decision(did)["question"] == text:
            return True
        return self.change(lambda d: self.store.set_question(d, text))

    def save_all(self):
        """Sichert alles Getippte, auch die halb fertige Idee."""
        return (self.save_question() and (not self.z.get("edit") or self.save_idea())
                and (not clean_text(self.z.get("title")) or self.add_idea()))

    def add_idea(self):
        z = self.z
        if not self.change(lambda did: self.store.add_proposal(
                did, z.get("title", ""), z.get("desc", ""), z.get("author"))):
            self.idea_field.focus_set()
            return False
        self.hint(None)
        z["author"] = None
        self.idea_field.delete(0, "end")
        z["desc"] = ""
        self.draw_ideas()
        self.draw_options()
        self.focus_idea()
        return True

    def draw_ideas(self):
        for child in self.idea_box.winfo_children():
            child.destroy()
        did = self.args.get("did")
        ideas = self.store.decision(did)["proposals"] if did else [{"null": True, "id": None}]
        consent = self.consent_method()
        if consent and len(ideas) > 1:
            self.idea_row.pack_forget()         # ein Vorschlag genügt; ändern geht an der Karte
            self.idea_row.master.configure(height=1)
        else:
            self.idea_row.pack(fill="x", pady=(0, 8))
        if len(ideas) > 6:
            Txt(self.idea_box, "→ " + self.t("ideas_many"), 14, True).pack(fill="x", pady=(0, 8))
        names = {p["id"]: p["name"] for p in self.store.profiles()}
        for idea in reversed(ideas[:-1]):       # neueste oben, direkt unter dem Feld
            card = self.card(self.idea_box, pady=(0, 6))
            if idea["id"] == self.z.get("edit"):
                self.idea_editor(card, idea)
                continue
            card.columnconfigure(0, weight=1)
            info = tk.Frame(card, bg=CARD)
            info.grid(row=0, column=0, sticky="ew")
            Txt(info, idea["title"], 22).pack(fill="x")
            more = " · ".join(filter(None, [
                self.t("by", name=names[idea["author"]]) if idea["author"] else "",
                idea["description"]]))
            if more:
                Txt(info, more, 14, fg=MUTED).pack(fill="x")
            Btn(card, self.t("edit"), lambda i=idea: self.edit_idea(i), pad=12).grid(row=0, column=1, padx=8)
            Btn(card, self.t("delete"), lambda i=idea: self.delete_idea(i), kind="danger", pad=12).grid(
                row=0, column=2)
        if consent:
            return
        card = self.card(self.idea_box, bg="#F7F0E0", pady=(0, 6))
        Txt(card, self.t("null"), 22).pack(fill="x")
        Txt(card, self.t("null_note"), 14, fg=MUTED).pack(fill="x")

    def edit_idea(self, idea):
        if self.z.get("edit") and not self.save_idea():
            return                      # erst die angefangene Änderung klären
        self.z.update(edit=idea["id"], e_title=idea["title"], e_desc=idea["description"],
                      e_author=idea["author"])
        self.draw_ideas()

    def idea_editor(self, card, idea):
        Txt(card, self.t("edit_title"), 14, True).pack(fill="x")
        title = Field(card, self.var("e_title", limit=MAX_CONSENT if self.consent_method() else MAX_TITLE), 22)
        title.pack(fill="x", pady=(2, 8))
        Txt(card, self.t("edit_desc"), 14, True).pack(fill="x")
        desc = Field(card, self.var("e_desc", limit=MAX_DESCRIPTION), 14)
        desc.pack(fill="x", pady=(2, 8))
        Txt(card, self.t("edit_author"), 14, True).pack(fill="x")

        def choose(pid):
            self.z["e_author"] = pid
            self.draw_ideas()
        self.author_choice(card, self.z["e_author"], choose)
        row = tk.Frame(card, bg=CARD)
        row.pack(fill="x")
        Btn(row, self.t("save"), self.save_idea, kind="primary").pack(side="right")
        Btn(row, self.t("cancel"), self.cancel_edit).pack(side="right", padx=10)
        for field in (title, desc):
            field.bind("<Return>", lambda e: self.save_idea())
            field.bind("<Escape>", lambda e: self.cancel_edit())
        title.focus_set()
        title.icursor("end")
        self.scroll.see(card.master)

    def author_choice(self, master, current, command):
        options = [(None, self.t("everyone"))] + [(p["id"], p["name"]) for p in self.store.profiles()]
        self.segments(master, options, current, command)

    def cancel_edit(self):
        self.z["edit"] = None
        self.hint(None)
        self.draw_ideas()
        self.focus_idea()

    def save_idea(self):
        z = self.z
        if not self.do(self.store.update_proposal, self.args["did"], z["edit"], title=z["e_title"],
                       description=z["e_desc"], author=z["e_author"]):
            return False
        self.cancel_edit()
        return True

    def delete_idea(self, idea):
        if self.do(self.store.delete_proposal, self.args["did"], idea["id"]):
            self.draw_ideas()
            self.draw_options()

    def draw_options(self):
        for child in self.option_box.winfo_children():
            child.destroy()
        is_open = self.z.get("options", False)

        def toggle():
            self.z["options"] = not is_open
            self.draw_options()
        Btn(self.option_box, self.t("less") + " ▴" if is_open else self.t("more") + " ▾", toggle).pack(
            anchor="w", pady=(4, 8))
        if not is_open:
            return
        box = self.card(self.option_box)
        consent = self.consent_method()

        def method(value):
            if not self.args.get("did"):
                self.args["method"] = value
                self.refresh()
            elif self.change(lambda d: self.store.set_method(d, value)):
                self.refresh()
        Txt(box, self.t("method_title"), 14, True).pack(fill="x")
        self.segments(box, [("stones", self.t("m_stones")), ("consent", self.t("m_consent"))],
                      "consent" if consent else "stones", method)
        if consent and self.idea_row.winfo_manager() == "":
            return
        Txt(box, self.t("next_desc"), 14, True).pack(fill="x")
        Field(box, self.var("desc", limit=MAX_DESCRIPTION), 14).pack(fill="x", pady=(2, 12))
        Txt(box, self.t("next_author"), 14, True).pack(fill="x")

        def author(pid):
            self.z["author"] = pid
            self.draw_options()
        self.author_choice(box, self.z.get("author"), author)
        if consent:
            return
        did, settings = self.args.get("did"), self.store.settings()
        d = self.store.decision(did) if did else {
            "scale": settings["default_scale"], "visibility": settings["default_visibility"]}

        def scale(value):
            if self.change(lambda d: self.store.set_scale(d, value)):
                self.draw_options()

        def visibility(value):
            if self.change(lambda d: self.store.set_visibility(d, value)):
                self.draw_options()
        Txt(box, self.t("scale_label"), 14, True).pack(fill="x")
        self.segments(box, self.scale_options(), d["scale"], scale)
        Txt(box, self.t("vis_label"), 14, True).pack(fill="x")
        self.segments(box, self.visibility_options(), d["visibility"], visibility)

    def scale_options(self):
        return [("quick", self.t("scale_quick")), ("exact", self.t("scale_exact"))]

    def visibility_options(self):
        return [("hidden", self.t("vis_hidden")), ("live", self.t("vis_live"))]

    def draw_present(self):
        for child in self.people_box.winfo_children():
            child.destroy()
        did, people = self.args.get("did"), self.store.profiles()
        here = self.store.decision(did)["present"] if did else [p["id"] for p in people]
        Txt(self.people_box, self.t("present_label"), 14, True).pack(fill="x")
        Txt(self.people_box, self.t("present_help"), 14, fg=MUTED).pack(fill="x", pady=(0, 8))

        def toggle(pid):
            if self.change(lambda d: self.store.set_present(d, pid, pid not in here)):
                self.draw_present()
        # Zwei Spalten nur, wenn alle Namen ganz hineinpassen; wie breit sie sind, hängt vom System ab
        fits = all(font(14, True).measure(p["name"]) <= 158 - 64 for p in people)
        self.person_buttons(self.people_box, people, here, toggle, width=158 if len(people) > 5 and fits else 324)

    def person_buttons(self, master, people, here, command, width):
        letters = initials(self.store.profiles())
        flow = Flow(master)
        flow.pack(fill="x")
        for p in people:
            on = p["id"] in here
            PersonBtn(flow, p, letters[p["id"]], self.t("is_here" if on else "not_here"),
                      lambda pid=p["id"]: command(pid), active=on, mark="✓" if on else "", width=width)

    def start_rating(self):
        if not self.save_all():
            return
        if not clean_text(self.z["question"]):
            self.hint(self.t("err_question_empty"), bad=True)
            self.question_field.focus_set()
            return
        did = self.args["did"]
        try:
            self.store.start_rating(did)
        except SKError as error:
            self.hint(self.error_text(error), bad=True)
            if error.code == "no_own_proposal":
                self.focus_idea()
            return
        self.open_decision(did)

    # ---- 2 Bewerten ------------------------------------------------------
    def v_hub(self, did, who=None):
        """Übergabe: wer ist dran? Sind alle fertig, kann hier noch jemand etwas ändern."""
        d, progress = self.store.decision(did), self.store.progress(did)
        people = {p["id"]: p for p in self.store.profiles()}
        letters = initials(list(people.values()))
        started = [pid for pid in progress["open"] if pid in d["ratings"]]
        who = who or (started + [progress["next"]])[0]      # wer angefangen hat, macht weiter
        self.stepper(2, (progress, who))
        Txt(self.page, d["question"], 22, justify="center", anchor="center").pack(fill="x", pady=(4, 12))
        if who:
            name = people[who]["name"]
            finished = who in progress["done"]
            Avatar(self.page, people[who], letters[who], 92).pack()
            Txt(self.page, self.t("turn_done" if finished else "turn", name=name), 28, True,
                justify="center", anchor="center").pack(fill="x", pady=(8, 0))
            if d["visibility"] == "hidden":
                Txt(self.page, self.t("look_away"), 16, fg=MUTED, justify="center", anchor="center").pack(
                    fill="x", pady=(4, 0))
            Btn(self.page, self.t("i_am", name=name), lambda: self.begin(did, who), kind="primary",
                size=26, height=92, width=520).pack(pady=(14, 20))
        else:
            Txt(self.page, self.t("all_done"), 28, True, justify="center", anchor="center").pack(fill="x")
            Btn(self.page, self.t("to_result"), lambda: self.show(self.v_result, did=did), kind="primary",
                size=26, height=92, width=520).pack(pady=(14, 20))
        others = [pid for pid in d["present"] if pid != who]
        Txt(self.page, self.t("someone_else" if who else "change_who"), 14, True).pack(fill="x", pady=(0, 6))
        flow = Flow(self.page)
        flow.pack(fill="x", pady=(0, 16))
        for pid in others:
            done = pid in progress["done"]
            PersonBtn(flow, people[pid], letters[pid], self.t("is_done" if done else "is_open"),
                      lambda p=pid: self.show(self.v_hub, did=did, who=p), mark="✓" if done else "", width=232)
        if d["visibility"] == "live" and progress["rated"]:
            box = self.card(self.page)
            Txt(box, self.t("live_title"), 18, True).pack(fill="x", pady=(0, 8))
            self.matrix(box, self.store.evaluate(did))

        def table():
            self.show(self.v_table, did=did)
        Btn(self.footer, self.t("enter_all"), table if d["visibility"] == "live" else lambda: self.ask(
            self.t("ask_table"), self.t("ask_table_yes"), table, danger=False)).pack(
                side="left", pady=(8, 14))
        Btn(self.footer, self.t("who_is_here"), lambda: self.show(self.v_people, did=did)).pack(
            side="left", padx=12, pady=(8, 14))
        if not d["ratings"]:
            def back():
                if self.do(self.store.back_to_collect, did):
                    self.open_decision(did)
            Btn(self.footer, self.t("back_to_ideas"), back).pack(side="left", pady=(8, 14))

    def next_open(self, did, pid, after=None):
        """Nächster unbewerteter Vorschlag hinter `after`, sonst der erste, sonst None."""
        ids = [v["id"] for v in self.store.decision(did)["proposals"]]
        rated = self.store.own_ratings(did, pid)
        start = ids.index(after) + 1 if after else 0
        return next((v for v in ids[start:] + ids[:start] if v not in rated), None)

    def begin(self, did, pid, after=None):
        vid = self.next_open(did, pid, after)
        if vid:
            self.show(self.v_rate, did=did, pid=pid, vid=vid)
        else:
            self.show(self.v_review, did=did, pid=pid)

    def person_line(self, pid, text):
        person = [p for p in self.store.profiles() if p["id"] == pid][0]
        row = tk.Frame(self.page, bg=BG)
        row.pack(fill="x")
        Avatar(row, person, initials(self.store.profiles())[pid], 44).pack(side="left")
        Txt(row, person["name"], 18, True).pack(side="left", padx=10)
        Txt(row, text, 14, fg=MUTED).pack(side="right")

    def v_rate(self, did, pid, vid):
        d, own = self.store.decision(did), self.store.own_ratings(did, pid)
        ids = [v["id"] for v in d["proposals"]]
        index = ids.index(vid)
        idea, before = d["proposals"][index], own.get(vid)
        self.stepper(2, (self.store.progress(did), pid))
        self.person_line(pid, self.t("idea_n", i=index + 1, n=len(ids)))
        Txt(self.page, self.t("how_much"), 22, fg=MUTED, justify="center", anchor="center").pack(
            fill="x", pady=(2, 0))
        Txt(self.page, self.title_of(idea), 32, True, justify="center", anchor="center").pack(
            fill="x", pady=(4, 4))
        if idea["description"]:
            Txt(self.page, idea["description"], 16, fg=MUTED, justify="center", anchor="center").pack(fill="x")

        def rate(value):
            if self.do(self.store.rate, did, pid, vid, value):
                self.begin(did, pid, vid)

        row = tk.Frame(self.page, bg=BG)
        row.pack(fill="x", pady=(12, 8))
        if d["scale"] == "quick":
            for value in range(3):
                row.columnconfigure(value, weight=1, uniform="r")
                QuickBtn(row, value, self.t("q%d" % value), self.t("no_stone"),
                         lambda v=value: rate(v), before == value).grid(
                             row=0, column=value, sticky="nsew", padx=6)

            def keys(event):
                if event.char in ("0", "1", "2") and event.char:
                    rate(int(event.char))
        else:
            buttons = []
            for value in range(11):
                row.columnconfigure(value, weight=1, uniform="r")
                button = ExactBtn(row, value, lambda v=value: rate(v), before == value)
                button.selected = self.z.get("choice") == value
                button.grid(row=0, column=value, sticky="nsew", padx=3)
                buttons.append(button)
            ends = tk.Frame(self.page, bg=BG)
            ends.pack(fill="x", padx=4)
            Txt(ends, self.t("e0"), 14, True).pack(side="left")
            Txt(ends, self.t("e10"), 14, True).pack(side="right")

            def keys(event):
                choice = self.z.get("choice")
                if event.char and event.char in "0123456789":
                    digit = int(event.char)
                    self.z["choice"] = 10 if choice == 1 and digit == 0 else digit
                    for value, button in enumerate(buttons):
                        button.select(value == self.z["choice"])
                elif event.keysym in ("Return", "KP_Enter") and choice is not None:
                    rate(choice)
        self.keys = keys
        note = self.t("quick_help" if d["scale"] == "quick" else "exact_help")
        if before is not None:
            note = self.t("so_far", v=before) + "   " + note
        Txt(self.page, note, 14, fg=MUTED, justify="center", anchor="center").pack(fill="x", pady=(6, 0))

        def back():
            if len(own) == len(ids):
                self.show(self.v_review, did=did, pid=pid)
            elif index:
                self.show(self.v_rate, did=did, pid=pid, vid=ids[index - 1])
            else:
                self.show(self.v_hub, did=did, who=pid)
        Btn(self.footer, "← " + self.t("back"), back, height=54).pack(side="left", pady=(8, 14))

    def v_review(self, did, pid):
        """Eigene Werte noch einmal ansehen und bestätigen."""
        d, own = self.store.decision(did), self.store.own_ratings(did, pid)
        self.stepper(2, (self.store.progress(did), pid))
        person = [p for p in self.store.profiles() if p["id"] == pid][0]
        self.heading(self.t("review", name=person["name"]), 24)
        for idea in d["proposals"]:
            card = self.card(self.page, pady=(0, 6))
            card.columnconfigure(0, weight=1)
            Txt(card, self.title_of(idea), 22).grid(row=0, column=0, sticky="ew")
            value = own[idea["id"]]
            if d["scale"] == "quick":
                Txt(card, self.t("q%d" % value), 14, wrap=230, justify="right").grid(row=0, column=1, padx=12)
            self.value_label(card, d["scale"], value, 20).grid(row=0, column=2)
            Btn(card, self.t("edit"), lambda v=idea["id"]: self.show(
                self.v_rate, did=did, pid=pid, vid=v)).grid(row=0, column=3, padx=(12, 0))
        Btn(self.footer, self.t("done"), lambda: self.open_decision(did), kind="primary", size=22,
            height=68, width=420).pack(pady=(8, 14))

    @staticmethod
    def value_label(master, scale, value, size=16):
        color = value_color(scale, value)
        return tk.Label(master, text=str(value), font=font(size, True), bg=color, fg=ink_on(color),
                        width=3, bd=0, pady=5, highlightthickness=0)

    def v_people(self, did):
        """Anwesenheit während der Bewertung ändern."""
        d = self.store.decision(did)
        asking = d["phase"] == "consent"
        given = d["consent"]["answers"] if asking else d["ratings"]
        self.stepper(2, ((self.store.consent_progress if asking else self.store.progress)(did), None), asking)
        self.heading(self.t("who_is_here"), pady=(8, 4))
        Txt(self.page, self.t("people_help"), 14, fg=MUTED).pack(fill="x", pady=(0, 12))
        people = self.store.profiles()

        def change(pid, drop=False):
            if self.do(self.store.set_present, did, pid, pid not in d["present"], drop_ratings=drop):
                self.refresh()

        def toggle(pid):
            if pid in given and len(d["present"]) > 1:
                name = [p["name"] for p in people if p["id"] == pid][0]
                self.ask(self.t("c_ask_leave" if asking else "ask_leave", name=name), self.t("ask_leave_yes"),
                         lambda: change(pid, True))
            else:
                change(pid)
        self.person_buttons(self.page, people, d["present"], toggle, width=240)
        Btn(self.footer, self.t("continue"), lambda: self.open_decision(did), kind="primary", size=22,
            height=68, width=420).pack(pady=(8, 14))

    # ---- 2 Alle fragen (Konsent) -----------------------------------------
    def v_consent(self, did, who=None):
        """Reihum: Kannst du damit leben? Antworten anderer sind hier nie zu sehen."""
        d, progress = self.store.decision(did), self.store.consent_progress(did)
        people = {p["id"]: p for p in self.store.profiles()}
        letters = initials(list(people.values()))
        who = who or progress["next"]
        self.stepper(2, (progress, who), True)

        def middle(text, size, bold=False, fg=INK, **pack):
            Txt(self.page, text, size, bold, fg=fg, justify="center", anchor="center").pack(fill="x", **pack)
        if who:
            name = people[who]["name"]
            Avatar(self.page, people[who], letters[who], 72).pack()
            middle(self.t("turn_done" if who in progress["done"] else "turn", name=name), 22, True, pady=(4, 8))
            self.proposal_text(d, middle)
            middle(self.t("c_question"), 22, fg=MUTED, pady=(6, 8))

            def answer(ok):
                if self.do(self.store.answer, did, who, ok, "" if ok else self.z.get("reason", "")):
                    self.open_decision(did)
                    return True
            row = tk.Frame(self.page, bg=BG)
            row.pack(fill="x", pady=(0, 8))
            if self.z.get("no"):
                Txt(row, self.t("c_reason"), 14, True).pack(fill="x")
                field = Field(row, self.var("reason", limit=MAX_DESCRIPTION), 22)
                field.pack(fill="x", pady=(2, 10))
                for enter in ("<Return>", "<KP_Enter>"):
                    field.bind(enter, lambda e: answer(False))

                def cancel():
                    self.z.update(no=False, reason="")
                    self.refresh()
                Btn(row, self.t("save"), lambda: answer(False), kind="primary", height=60).pack(side="right")
                Btn(row, self.t("cancel"), cancel, height=60).pack(side="right", padx=12)
                field.focus_set()
                self.dirty = lambda: bool(clean_text(self.z.get("reason")))
            else:
                def no():
                    self.z["no"] = True
                    self.refresh()
                for column, (key, kind, action) in enumerate((("c_yes", "go", lambda: answer(True)),
                                                              ("c_no", "danger", no))):
                    row.columnconfigure(column, weight=1, uniform="c")
                    Btn(row, self.t(key), action, kind=kind, size=22, height=100).grid(
                        row=0, column=column, sticky="nsew", padx=6)
                middle(self.t("c_help"), 14, fg=MUTED, pady=(0, 12))
        else:
            middle(self.t("all_done"), 28, True)
            Btn(self.page, self.t("to_result"), lambda: self.show(self.v_agreed, did=did), kind="primary",
                size=26, height=92, width=520).pack(pady=(14, 20))
        Txt(self.page, self.t("someone_else" if who else "change_who"), 14, True).pack(fill="x", pady=(0, 6))
        flow = Flow(self.page)
        flow.pack(fill="x", pady=(0, 16))
        for pid in d["present"]:
            if pid != who:
                done = pid in progress["done"]
                PersonBtn(flow, people[pid], letters[pid], self.t("is_done" if done else "is_open"),
                          lambda p=pid: self.go(self.v_consent, did=did, who=p), mark="✓" if done else "",
                          width=232)
        if d["method"] == "consent":
            Btn(self.footer, self.t("who_is_here"), lambda: self.go(self.v_people, did=did)).pack(
                side="left", padx=(0, 12), pady=(8, 14))
        self.stop_button(did, d)

    def proposal_text(self, d, middle):
        """Frage und Vorschlag; die Erläuterung nur, solange der Vorschlag unverändert ist."""
        consent = d["consent"]
        middle(d["question"], 16, fg=MUTED)
        middle(consent["text"], 28, True, pady=(2, 2))
        idea = [v for v in d["proposals"] if v["id"] == consent["proposal"]][0]
        if idea["description"] and idea["title"] == consent["text"]:
            middle(idea["description"], 16, fg=MUTED)

    def stop_button(self, did, d):
        def stop():
            if self.do(self.store.stop_consent, did):
                self.open_decision(did)
        Btn(self.footer, "← " + self.t("c_to_idea" if d["method"] == "consent" else "c_to_stones"),
            lambda: self.ask(self.t("c_ask_stop"), self.t("c_ask_stop_yes"), stop)
            if d["consent"]["answers"] else stop()).pack(side="left", pady=(8, 14))

    def v_agreed(self, did):
        """Alle sind gefragt: Entweder gilt der Vorschlag, oder ihr ändert ihn und fragt noch einmal."""
        d, progress = self.store.decision(did), self.store.consent_progress(did)
        consent = d["consent"]
        self.stepper(3, (progress, None), True)
        if progress["objections"]:
            names = {p["id"]: p["name"] for p in self.store.profiles()}
            self.heading(self.t("c_not_yet"), pady=(4, 8))
            box = self.card(self.page)
            Txt(box, consent["text"], 22, True).pack(fill="x", pady=(0, 6))
            self.objections(box, [{"name": names[p], "reason": consent["answers"][p]["reason"]}
                                  for p in progress["objections"]])
            box = self.card(self.page)
            Txt(box, self.t("c_change"), 18, True).pack(fill="x", pady=(0, 6))
            field = Field(box, self.var("text", consent["text"], limit=MAX_CONSENT), 22)
            field.pack(fill="x", pady=(0, 4))
            self.dirty = lambda: clean_text(self.z["text"]) != consent["text"]

            def again():
                if self.do(self.store.revise, did, self.z["text"]):
                    self.open_decision(did)
            for enter in ("<Return>", "<KP_Enter>"):
                field.bind(enter, lambda e: again())
            field.focus_set()
            field.icursor("end")
            Btn(self.footer, self.t("c_again"), again, kind="primary", size=20, height=64, pad=36).pack(
                side="right", pady=(8, 14))
        else:
            self.agreed_card(d["question"], consent["text"])
            box = self.card(self.page)
            Txt(box, self.t("review_label"), 16, True).pack(fill="x")

            def choose(days):
                self.z["days"] = days
                self.refresh()
            self.segments(box, [(n, self.t("review_%d" % n)) for n in (0, 7, 28, 90)],
                          self.z.setdefault("days", 0), choose)

            def accept():
                if self.do(self.store.close, did, review_days=self.z["days"]):
                    self.show(self.v_archived, aid=did)
                    self.hint(self.t("saved_archive"))
            Btn(self.footer, self.t("accept"), accept, kind="go", size=20, height=64, pad=36).pack(
                side="right", pady=(8, 14))
        self.consent_log(consent)
        Btn(self.footer, self.t("c_change_answer"), lambda: self.go(self.v_consent, did=did)).pack(
            side="left", padx=(0, 12), pady=(8, 14))
        self.stop_button(did, d)

    def objections(self, box, entries):
        for entry in entries:
            line = tk.Frame(box, bg=CARD)
            line.pack(fill="x", pady=4)
            tk.Frame(line, bg=RED, width=5).pack(side="left", fill="y")
            Txt(line, self.t("c_objection", **entry), 18).pack(side="left", fill="x", expand=True, padx=(12, 0))

    def agreed_card(self, question, text):
        box = self.card(self.page, PALE_GREEN, GREEN)
        for part, size, bold in ((question, 22, False), (text, 32, True), (self.t("c_ok"), 18, False)):
            Txt(box, part, size, bold, justify="center", anchor="center").pack(fill="x", pady=2)

    def consent_log(self, consent):
        if consent["log"]:
            box = self.card(self.page)
            Txt(box, self.t("c_before"), 18, True).pack(fill="x", pady=(0, 4))
            for entry in consent["log"]:
                Txt(box, entry["text"], 16).pack(fill="x", pady=(6, 0))
                self.objections(box, entry["objections"])

    # ---- Tabellen --------------------------------------------------------
    def v_table(self, did):
        d = self.store.decision(did)
        people = [p for p in self.store.profiles() if p["id"] in d["present"]]
        self.stepper(2, (self.store.progress(did), None))
        self.heading(self.t("table_title"), pady=(8, 4))

        def save(table):
            self.store.rate_many(did, table)
            self.open_decision(did)
            self.hint(self.t("saved"))
        self.table(d, people, initials(self.store.profiles()), save,
                   lambda: self.show(self.v_hub, did=did)
                   if self.store.progress(did)["complete"] else self.open_decision(did))

    def v_correct(self, aid):
        snapshot = self.store.archived(aid)
        self.heading(self.t("correct_title"), pady=(8, 4))

        def save(table):
            changes = self.store.correct(aid, table)
            self.show(self.v_archived, aid=aid)
            self.hint(self.t("corrected" if changes else "nothing_changed"))
        self.table(snapshot, snapshot["people"], initials(snapshot["people"] + snapshot["absent"]), save,
                   lambda: self.show(self.v_archived, aid=aid))

    def table(self, d, people, letters, save, back):
        """Eingabetabelle für „Alle eingeben“ und „Korrigieren“."""
        highest = SCALES[d["scale"]]
        Txt(self.page, self.t("table_help", max=highest), 14, fg=MUTED).pack(fill="x", pady=(0, 10))
        grid = self.card(self.page)
        grid.columnconfigure(0, weight=1)
        self.person_header(grid, people, letters)
        self.cells, start = {}, {}
        for r, idea in enumerate(d["proposals"], 1):
            Txt(grid, self.title_of(idea), 22).grid(row=r, column=0, sticky="ew", pady=4)
            for c, person in enumerate(people, 1):
                key = (person["id"], idea["id"])
                value = d["ratings"].get(key[0], {}).get(key[1])
                start[key] = "" if value is None else str(value)
                field = Field(grid, self.var(key, start[key], limit=6), 18, width=3, justify="center")
                field.grid(row=r, column=c, padx=2, pady=4)
                field.bind("<FocusIn>", lambda e: (self.scroll.see(e.widget),
                                                   e.widget.selection_range(0, "end")))
                for enter in ("<Return>", "<KP_Enter>"):
                    field.bind(enter, lambda e: e.widget.tk_focusNext().focus_set())
                self.cells[key] = field
        z = self.z
        self.dirty = lambda: any(z[key].strip() != text for key, text in start.items())

        def submit():
            table = {}
            for (pid, vid) in self.cells:
                table.setdefault(pid, {})[vid] = z[pid, vid]
            for field in self.cells.values():
                field.configure(bg=CARD, highlightbackground="#B9AC90")
            try:
                save(table)
            except SKError as error:
                bad = error.details.get("fields")
                if not bad:
                    self.hint(self.error_text(error), bad=True)
                    return
                names = {p["id"]: p["name"] for p in people}
                titles = {v["id"]: self.title_of(v) for v in d["proposals"]}
                text = ", ".join(self.t("cell", name=names[p], title=titles[v]) for p, v in bad[:3])
                if len(bad) > 3:
                    text += " " + self.t("and_more", n=len(bad) - 3)
                self.hint(self.t("table_bad", cells=text, max=highest), bad=True)
                for key in bad:
                    self.cells[key].configure(bg="#F9C9C5", highlightbackground=RED)
                self.cells[bad[0]].focus_set()
        Btn(self.footer, self.t("save"), submit, kind="primary", size=20, height=60, width=300).pack(
            side="right", pady=(8, 14))
        Btn(self.footer, "← " + self.t("back"), lambda: self.leaving(back), height=60).pack(
            side="left", pady=(8, 14))
        next(iter(self.cells.values())).focus_set()

    @staticmethod
    def person_header(grid, people, letters):
        for c, person in enumerate(people, 1):
            head = tk.Frame(grid, bg=CARD)
            head.grid(row=0, column=c, padx=2, pady=(0, 6))
            Avatar(head, person, letters[person["id"]], 40).pack()
            width = 88 if len(people) <= 6 else 56
            tk.Label(head, text=elide(font(14), person["name"], width), font=font(14), bg=CARD, fg=INK,
                     bd=0).pack()

    def matrix(self, master, result):
        """Alle Werte mit Summe und Rang; Abwesende stehen darunter."""
        people = result["people"]
        letters = initials(people + result["absent"])
        grid = tk.Frame(master, bg=CARD)
        grid.pack(fill="x")
        grid.columnconfigure(0, weight=1)
        self.person_header(grid, people, letters)
        last = len(people) + 1
        for c, key in ((last, "sum"), (last + 1, "rank")):
            tk.Label(grid, text=self.t(key), font=font(14, True), bg=CARD, fg=INK).grid(
                row=0, column=c, padx=4, sticky="s", pady=(0, 6))
        for r, row in enumerate(result["rows"], 1):
            Txt(grid, self.title_of(row), 22, row["winner"]).grid(row=r, column=0, sticky="ew", pady=3)
            for c, person in enumerate(people, 1):
                value = row["values"][person["id"]]
                if value is None:
                    cell = tk.Label(grid, text="…", font=font(16), bg="#F4EDDD", fg=MUTED, width=3, pady=5)
                else:
                    cell = self.value_label(grid, result["scale"], value)
                cell.grid(row=r, column=c, padx=2, pady=3)
            for c, value in ((last, row["sum"]), (last + 1, row["rank"])):
                tk.Label(grid, text="–" if value is None else str(value), font=font(18, True), bg=CARD,
                         fg=INK).grid(row=r, column=c, padx=4)
        for r, person in enumerate(result["absent"], len(result["rows"]) + 1):
            line = tk.Frame(grid, bg=CARD)
            line.grid(row=r, column=0, columnspan=last + 2, sticky="w", pady=(6, 0))
            Avatar(line, person, letters[person["id"]], 36).pack(side="left")
            Txt(line, person["name"], 14, True).pack(side="left", padx=(8, 12))
            Txt(line, self.t("not_voted"), 14, fg=MUTED).pack(side="left")

    # ---- 3 Auswerten -----------------------------------------------------
    def v_result(self, did):
        d = self.store.decision(did)
        self.stepper(3, (self.store.progress(did), None))

        def ask_all(vid):
            if self.do(self.store.start_consent, did, vid):
                self.open_decision(did)
        self.result_body(d["question"], self.store.evaluate(did), ask_all)

        def accept():
            if self.do(self.store.close, did):
                self.show(self.v_archived, aid=did)
                self.hint(self.t("saved_archive"))
        Btn(self.footer, self.t("accept"), accept, kind="go", size=20, height=64, pad=36).pack(
            side="right", pady=(8, 14))
        Btn(self.footer, self.t("improve"), lambda: self.improve(did), height=64).pack(
            side="right", padx=12, pady=(8, 14))
        Btn(self.footer, self.t("change_rating"), lambda: self.show(self.v_hub, did=did),
            height=64).pack(side="left", pady=(8, 14))

    def improve(self, did):
        new = []
        if self.do(lambda: new.append(self.store.new_round(did))):
            self.show(self.v_collect, did=new[0])

    def result_body(self, question, result, ask_all=None, agreed=False):
        """Gewinner, Haufen, Nachfragen, Tabelle: das Wichtigste zuerst.

        `ask_all(vid)` bietet an, zu einem Gewinner noch alle zu fragen. Haben schon alle Ja
        gesagt (`agreed`), steht das Ergebnis darüber, hier folgen nur noch die Steine.
        """
        winners = [row for row in result["rows"] if row["winner"]]
        if winners and not agreed:
            self.winner_cards(question, winners, ask_all)
        self.heap_card(result)
        if winners and not agreed:
            box = self.card(self.page)
            Txt(box, self.t("ask_title"), 20, True).pack(fill="x", pady=(0, 4))
            for item in result["strong"]:
                key = "ask_null" if item["null"] else "ask_line"
                line = tk.Frame(box, bg=CARD)
                line.pack(fill="x", pady=4)
                tk.Frame(line, bg=RED, width=5).pack(side="left", fill="y")
                Txt(line, self.t(key, name=item["name"], title=self.title_of(item)), 16).pack(
                    side="left", fill="x", expand=True, padx=(12, 0))
            if not result["strong"]:
                Txt(box, self.t("ask_none"), 16).pack(fill="x")
            if result["scale"] == "exact":
                Txt(box, self.t("ask_from", n=result["threshold"]), 14, fg=MUTED).pack(fill="x", pady=(6, 0))
            if ask_all and len(winners) == 1 and not winners[0]["null"]:
                Btn(box, self.t("c_ask_all"), lambda: ask_all(winners[0]["id"])).pack(anchor="w", pady=(12, 0))
        self.matrix_box = tk.Frame(self.page, bg=BG)
        self.matrix_box.pack(fill="x")
        self.draw_matrix(result)

    def draw_matrix(self, result):
        for child in self.matrix_box.winfo_children():
            child.destroy()
        is_open = self.z.get("matrix", False)

        def toggle():
            self.z["matrix"] = not is_open
            self.draw_matrix(result)
        Btn(self.matrix_box, self.t("all_ratings") + (" ▴" if is_open else " ▾"), toggle).pack(
            anchor="w", pady=(0, 10))
        if is_open:
            self.matrix(self.card(self.matrix_box), result)

    def winner_cards(self, question, winners, ask_all=None):
        if len(winners) == 1:
            row = winners[0]
            box = self.card(self.page, PALE_GREEN, GREEN)
            Txt(box, question, 22, justify="center", anchor="center").pack(fill="x")
            Txt(box, self.title_of(row), 36, True, justify="center", anchor="center").pack(fill="x", pady=6)
            line = self.t("null_line") if row["null"] else self.t("winner_line", title=row["title"])
            Txt(box, line, 18, justify="center", anchor="center").pack(fill="x")
            return
        Txt(self.page, question, 22, justify="center", anchor="center").pack(fill="x")
        Txt(self.page, self.t("tie_line"), 20, True, justify="center", anchor="center").pack(
            fill="x", pady=(2, 8))
        grid = tk.Frame(self.page, bg=BG)
        grid.pack(fill="x", pady=(0, 12))
        columns = 2 if len(winners) in (2, 4) else 3
        for c in range(columns):
            grid.columnconfigure(c, weight=1, uniform="w")
        for i, row in enumerate(winners):
            box = tk.Frame(grid, bg=PALE_GREEN, highlightthickness=2, highlightbackground=GREEN)
            box.grid(row=i // columns, column=i % columns, sticky="nsew", padx=5, pady=5)
            Txt(box, self.title_of(row), 28, True, justify="center", anchor="center").pack(
                fill="both", expand=True, padx=12, pady=18)
            if ask_all and not row["null"]:
                Btn(box, self.t("m_consent"), lambda v=row["id"]: ask_all(v)).pack(pady=(0, 14))

    def heap_card(self, result):
        quick, final = result["scale"] == "quick", result["complete"]
        letters = initials(result["people"] + result["absent"])
        box = self.card(self.page)
        title = self.t(("heap_line" if quick else "bar_line") if final else "heaps_plain")
        Txt(box, title, 20, True).pack(fill="x")
        Txt(box, self.t("heap_help" if quick else "bar_help"), 14, fg=MUTED).pack(fill="x", pady=(0, 6))
        rows = sorted(result["rows"], key=lambda r: r["sum"])
        most = max(1, rows[-1]["sum"])
        for row in rows:
            tk.Frame(box, bg=LINE, height=1).pack(fill="x")
            line = tk.Frame(box, bg=CARD)
            line.pack(fill="x", pady=6)
            line.columnconfigure(1, weight=1)
            names = tk.Frame(line, bg=CARD)
            names.grid(row=0, column=0, sticky="w")
            tk.Frame(names, bg=CARD, width=350).pack()
            Txt(names, self.title_of(row), 22, row["winner"], wrap=340).pack(anchor="w")
            if row["winner"]:
                Txt(names, "✓ " + self.t("wins"), 14, True, "#1D6B3C").pack(anchor="w")
            parts = [(p["color"], letters[p["id"]], row["values"][p["id"]]) for p in result["people"]]
            if row["sum"] == 0:
                Txt(line, self.t("nobody"), 14, fg=MUTED).grid(row=0, column=1, sticky="w", padx=8)
            elif quick:
                self.heap(line, parts).grid(row=0, column=1, sticky="w", padx=8)
            else:
                self.stacked_bar(line, parts, most).grid(row=0, column=1, sticky="ew", padx=8)
            tk.Label(line, text=str(row["sum"]), font=font(28, True), bg=CARD, fg=INK, width=3).grid(
                row=0, column=2)
        flow = Flow(box, gap=14)
        flow.pack(fill="x", pady=(8, 0))
        for person in result["people"]:
            tag = tk.Frame(flow, bg=CARD)
            Avatar(tag, person, letters[person["id"]], 32).pack(side="left")
            Txt(tag, person["name"], 14).pack(side="left", padx=(5, 0))

    @staticmethod
    def heap(master, parts):
        """Steine als Haufen mit höchstens drei Lagen; jeder Stein trägt Farbe und Kürzel."""
        stones = [(color, letters) for color, letters, value in parts for _ in range(value)]
        base = 1
        while base + max(0, base - 1) + max(0, base - 2) < len(stones):
            base += 1
        w, h, lift = 44, 34, 27
        layers, left = [], stones
        for size in (base, base - 1, base - 2):
            if left:
                layers.append(left[:size])
                left = left[size:]
        height = h + lift * (len(layers) - 1) + 4
        canvas = tk.Canvas(master, bg=CARD, highlightthickness=0, bd=0, width=base * (w + 2) + 4,
                           height=height)
        for level, layer in enumerate(layers):
            for i, (color, letters) in enumerate(layer):
                draw_stone(canvas, 2 + level * (w + 2) / 2 + i * (w + 2),
                           height - 2 - h - level * lift, w, h, color, letters)
        return canvas

    @staticmethod
    def stacked_bar(master, parts, most):
        """Gestapelter Balken; alle Balken einer Auswertung haben denselben Maßstab."""
        canvas = tk.Canvas(master, bg=CARD, highlightthickness=0, bd=0, width=200, height=46)

        def draw(event):
            canvas.delete("all")
            unit, x, missing = (event.width - 4) / most, 2, False
            for color, letters, value in parts:
                if not value:
                    continue
                w = value * unit
                canvas.create_rectangle(x, 3, x + w, 43, fill=color, outline=INK, width=1.5)
                text = "%s %d" % (letters, value)
                if font(14, True).measure(text) + 6 <= w:
                    canvas.create_text(x + w / 2, 23, text=text, font=font(14, True), fill=ink_on(color))
                else:
                    missing = True
                x += w
            height = 46
            if missing:                 # zu schmal für Schrift: alle Werte unter den Balken
                values = canvas.create_text(
                    2, 48, anchor="nw", font=font(14), fill=INK, width=event.width - 4,
                    text=" · ".join("%s\u00a0%d" % (k, v) for _, k, v in parts if v))
                height = canvas.bbox(values)[3] + 2
            if height != int(float(str(canvas.cget("height")))):
                canvas.configure(height=height)
        canvas.bind("<Configure>", draw)
        return canvas

    # ---- Archiv ----------------------------------------------------------
    def v_archive(self, page=0):
        self.heading(self.t("archive_title"))
        entries = self.store.archive()
        if not entries:
            Txt(self.page, self.t("archive_empty"), 16, fg=MUTED).pack(fill="x")
        size = 20                       # seitenweise, damit auch ein volles Archiv flott bleibt
        page = min(page, max(0, len(entries) - 1) // size)      # letzte Seite leer gelöscht

        def delete(aid):
            if self.do(self.store.delete_archived, aid):
                self.show(self.v_archive, page=page)
        for snapshot in entries[page * size:(page + 1) * size]:
            card = self.card(self.page)
            card.columnconfigure(0, weight=1)
            info = tk.Frame(card, bg=CARD)
            info.grid(row=0, column=0, sticky="ew")
            Txt(info, snapshot["question"], 22, True).pack(fill="x")
            if snapshot["status"] == "continued":
                line = self.t("continued")
            elif snapshot["consent"]:
                line = self.t("result_was", titles=snapshot["consent"]["text"])
            else:
                rows = self.store.evaluate_archived(snapshot["id"])["rows"]
                line = self.t("result_was", titles=" / ".join(
                    self.title_of(r) for r in rows if r["winner"]))
            Txt(info, line, 22).pack(fill="x", pady=(2, 0))
            when = self.date(snapshot["closed"])
            if snapshot["round"] > 1:
                when = self.t("round", n=snapshot["round"]) + " · " + when
            Txt(info, when, 14, fg=MUTED).pack(fill="x", pady=(2, 0))
            Btn(card, self.t("show"), lambda a=snapshot["id"]: self.show(self.v_archived, aid=a, page=page),
                kind="primary").grid(row=0, column=2)
            Btn(card, self.t("delete"), lambda a=snapshot: self.ask(
                self.t("ask_delete", question=a["question"]), self.t("delete"),
                lambda: delete(a["id"])), kind="danger").grid(row=0, column=1, padx=12)
        row = tk.Frame(self.page, bg=BG)
        row.pack(fill="x", pady=8)
        if page:
            Btn(row, self.t("newer_entries"), lambda: self.show(self.v_archive, page=page - 1)).pack(side="left")
        if len(entries) > (page + 1) * size:
            Btn(row, self.t("more_entries"), lambda: self.show(self.v_archive, page=page + 1)).pack(side="right")

    def v_archived(self, aid, origin=None, page=0):
        """Abgelegte Entscheidung. `origin` ist die offene Runde, aus der man kommt."""
        snapshot = self.store.archived(aid)
        consent = snapshot["consent"]
        done = snapshot["status"] == "done"
        when = self.date(snapshot["closed"])
        if snapshot["round"] > 1:
            when = self.t("round", n=snapshot["round"]) + " · " + when
        row = tk.Frame(self.page, bg=BG)
        row.pack(fill="x", pady=(0, 8))
        Txt(row, when, 14, fg=MUTED).pack(side="left")
        if snapshot["previous"]:
            Btn(row, self.t("see_previous"), lambda: self.show(
                self.v_archived, aid=snapshot["previous"], origin=origin)).pack(side="right")
        if not done:
            Txt(self.page, snapshot["question"], 22, True).pack(fill="x")
            Txt(self.page, self.t("continued_note"), 16).pack(fill="x", pady=(4, 12))
        if consent:
            self.agreed_card(snapshot["question"], consent["text"])
            if snapshot["review"]:
                year, month, day = snapshot["review"].split("-")
                Txt(self.page, self.t("review_on", day=int(day), year=year, month=self.t(
                    "months").split()[int(month) - 1]), 16, True).pack(fill="x", pady=(0, 12))
            self.consent_log(consent)
        if snapshot["method"] == "stones":
            self.result_body(snapshot["question"], self.store.evaluate_archived(aid), agreed=bool(consent))
        if snapshot["log"]:
            box = self.card(self.page)
            Txt(box, self.t("log_title"), 18, True).pack(fill="x", pady=(0, 4))
            for entry in snapshot["log"]:
                Txt(box, self.t("log_line", date=self.date(entry["date"]), name=entry["name"],
                                title=self.title_of(entry), old=entry["old"], new=entry["new"]), 14).pack(
                                    fill="x", pady=2)
        Btn(self.footer, "← " + self.t("back"), lambda: self.open_decision(origin) if origin
            else self.show(self.v_archive, page=page), height=56).pack(side="left", pady=(8, 14))
        if done:
            Btn(self.footer, self.t("review_new" if consent else "improve"), lambda: self.improve(aid),
                height=56).pack(side="right", pady=(8, 14))
            if not consent:
                Btn(self.footer, self.t("correct"), lambda: self.show(self.v_correct, aid=aid),
                    height=56).pack(side="right", padx=12, pady=(8, 14))

    # ---- Familie ---------------------------------------------------------
    def v_family(self):
        people, z = self.store.profiles(), self.z
        letters = initials(people)
        edit = z.get("edit")
        owners = {p["color"]: p for p in people if p["id"] != edit}
        if z.get("color") in owners or not z.get("color"):
            z["color"] = next((c for c in PERSON_COLORS if c not in owners), PERSON_COLORS[0])
        self.heading(self.t("family_title" if len(people) >= 2 else "family_first"), pady=(8, 4))
        if len(people) < 2:
            Txt(self.page, self.t("family_need"), 14, fg=MUTED).pack(fill="x", pady=(0, 10))

        if len(people) >= MAX_PEOPLE and not edit:
            Txt(self.page, self.t("err_too_many_profiles", max=MAX_PEOPLE), 16).pack(fill="x", pady=(0, 12))
        else:
            self.person_form(edit, owners, letters)
        for person in people:
            self.person_card(person, letters[person["id"]])
        if len(people) >= 2 and not edit:
            Btn(self.footer, self.t("continue"), lambda: self.go(self.v_home), kind="primary", size=22,
                height=68, width=420).pack(pady=(8, 14))

    def person_form(self, edit, owners, letters):
        z = self.z
        saved = {p["id"]: p["name"] for p in self.store.profiles()}.get(edit, "")
        self.dirty = lambda: clean_text(z["name"]) != saved
        form = self.card(self.page)
        Txt(form, self.t("name_label"), 14, True).pack(fill="x")
        row = tk.Frame(form, bg=CARD)
        row.pack(fill="x", pady=(2, 8))
        self.name_field = Field(row, self.var("name", limit=MAX_NAME), 22)
        Btn(row, self.t("save" if edit else "add"), self.save_person, kind="primary", height=54).pack(
            side="right", padx=(10, 0))
        if edit:
            Btn(row, self.t("cancel"), lambda: self.show(self.v_family), height=54).pack(
                side="right", padx=(10, 0))
        self.name_field.pack(side="left", fill="x", expand=True)
        for enter in ("<Return>", "<KP_Enter>"):
            self.name_field.bind(enter, lambda e: self.save_person())
        Txt(form, self.t("color_label"), 14, True).pack(fill="x")
        flow = Flow(form)
        flow.pack(fill="x", pady=(4, 0))

        def choose(color):
            if color in owners:
                self.hint(self.t("color_taken", name=owners[color]["name"]), bad=True)
            else:
                z["color"] = color
                self.refresh()
        for color in PERSON_COLORS:
            owner = letters[owners[color]["id"]] if color in owners else ""
            ColorBtn(flow, color, lambda c=color: choose(c), color == z["color"], owner)
        self.name_field.focus_set()
        self.name_field.icursor("end")

    def person_card(self, person, letters):
        card = self.card(self.page, pady=(0, 6))
        card.columnconfigure(1, weight=1)
        Avatar(card, person, letters, 46).grid(row=0, column=0, padx=(0, 14))
        Txt(card, person["name"], 22).grid(row=0, column=1, sticky="ew")

        def edit():
            self.show(self.v_family)
            self.z.update(edit=person["id"], name=person["name"], color=person["color"])
            self.refresh()

        def delete():
            if self.do(self.store.delete_profile, person["id"]):
                self.show(self.v_family)
        Btn(card, self.t("edit"), edit).grid(row=0, column=2, padx=10)
        Btn(card, self.t("delete"), lambda: self.ask(
            self.t("ask_person", name=person["name"]), self.t("delete"), delete), kind="danger").grid(
                row=0, column=3)

    def save_person(self):
        z = self.z
        if z.get("edit"):
            saved = self.do(self.store.update_profile, z["edit"], name=z["name"], color=z["color"])
        else:
            saved = self.do(self.store.add_profile, z["name"], z["color"])
        if saved:
            self.show(self.v_family)
        else:
            self.name_field.focus_set()

    # ---- Einstellungen ---------------------------------------------------
    def v_settings(self):
        settings = self.store.settings()
        self.heading(self.t("set_title"))

        def setter(key):
            def change(value):
                if self.do(self.store.update_settings, **{key: value}):
                    self.refresh()
            return change
        for label, options, key in (
                ("set_scale", self.scale_options(), "default_scale"),
                ("set_vis", self.visibility_options(), "default_visibility"),
                ("set_threshold", [(n, str(n)) for n in range(1, 11)], "threshold")):
            box = self.card(self.page)
            Txt(box, self.t(label), 16, True).pack(fill="x")
            self.segments(box, options, settings[key], setter(key))
        box = self.card(self.page)
        Txt(box, self.t("set_language"), 16, True).pack(fill="x")
        self.segments(box, [("de", "Deutsch"), ("en", "English")], self.lang, self.set_language)


def main():
    try:
        app = App()
    except tk.TclError as error:
        print("SK-Familie braucht einen Bildschirm. / SK-Familie needs a display.\n(%s)" % error,
              file=sys.stderr)
        sys.exit(1)
    if "--selbsttest" in sys.argv:      # prüft beim Bauen, ob das fertige Programm wirklich startet
        app.root.update()
        app.root.destroy()
        return
    app.root.mainloop()


if __name__ == "__main__":
    main()
