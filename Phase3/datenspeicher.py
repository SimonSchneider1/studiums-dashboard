"""
Speicherung der Studiendaten in einer JSON-Datei.

JSON kann nur einfache Datentypen wie Text, Zahlen, Listen und
Woerterbuecher speichern. Objekte, Enumerationen und Datumsangaben
muessen deshalb beim Speichern in solche einfachen Typen uebersetzt
und beim Laden wieder in Objekte zurueckverwandelt werden.

Diese Uebersetzung ist die einzige Aufgabe dieser Klasse. Dadurch
weiss weder das Datenmodell noch die Oberflaeche etwas davon, wie
und wo die Daten abgelegt sind.
"""

import json
import os
from datetime import date

from modelle import (
    Lerneinheit,
    Modul,
    ModulStatus,
    PruefungsArt,
    Semester,
    Studiengang,
)


class DatenSpeicher:
    """Laedt und speichert einen Studiengang in einer JSON-Datei."""

    def __init__(self, dateipfad: str = "daten.json") -> None:
        self.__dateipfad: str = dateipfad

    def get_dateipfad(self) -> str:
        return self.__dateipfad

    def existiert(self) -> bool:
        """Prueft, ob bereits eine Datendatei vorhanden ist."""
        return os.path.exists(self.__dateipfad)

    # ------------------------------------------------------------------
    # Speichern
    # ------------------------------------------------------------------

    def speichern(self, studiengang: Studiengang) -> None:
        """Schreibt den kompletten Studiengang in die JSON-Datei."""
        daten = self.__studiengang_zu_dict(studiengang)
        with open(self.__dateipfad, "w", encoding="utf-8") as datei:
            json.dump(daten, datei, indent=4, ensure_ascii=False)

    def __studiengang_zu_dict(self, studiengang: Studiengang) -> dict:
        """Wandelt den Studiengang in ein Woerterbuch um."""
        semester_liste = []
        for semester in studiengang.get_semester():
            semester_liste.append(self.__semester_zu_dict(semester))

        lerneinheiten_liste = []
        for lerneinheit in studiengang.get_lerneinheiten():
            lerneinheiten_liste.append(
                {
                    "kalender_woche": lerneinheit.get_kalender_woche(),
                    "jahr": lerneinheit.get_jahr(),
                    "stunden": lerneinheit.get_stunden(),
                }
            )

        return {
            "name": studiengang.get_name(),
            "gesamt_ects": studiengang.get_gesamt_ects(),
            "anzahl_module": studiengang.get_anzahl_module(),
            "dauer_jahre": studiengang.get_dauer_jahre(),
            "ziel_note": studiengang.get_ziel_note(),
            "ziel_stunden_woche": studiengang.get_ziel_stunden_woche(),
            "semester": semester_liste,
            "lerneinheiten": lerneinheiten_liste,
        }

    def __semester_zu_dict(self, semester: Semester) -> dict:
        """Wandelt ein Semester samt seiner Module in ein Woerterbuch um."""
        module_liste = []
        for modul in semester.get_module():
            module_liste.append(self.__modul_zu_dict(modul))

        return {
            "nummer": semester.get_nummer(),
            "start_datum": semester.get_start_datum().isoformat(),
            "end_datum": semester.get_end_datum().isoformat(),
            "module": module_liste,
        }

    def __modul_zu_dict(self, modul: Modul) -> dict:
        """Wandelt ein Modul samt seiner Pruefungsleistung um."""
        pruefung = modul.get_pruefungsleistung()

        # Ein Datum kann leer sein, solange die Pruefung nicht abgelegt wurde.
        datum = pruefung.get_datum()
        if datum is None:
            datum_text = None
        else:
            datum_text = datum.isoformat()

        return {
            "name": modul.get_name(),
            "ects": modul.get_ects(),
            # Vom Enum wird der Name gespeichert, nicht der Anzeigetext.
            # Dadurch bleibt die Datei stabil, falls sich die Beschriftung
            # spaeter einmal aendert.
            "status": modul.get_status().name,
            "pruefungsleistung": {
                "art": pruefung.get_art().name,
                "note": pruefung.get_note(),
                "datum": datum_text,
            },
        }

    # ------------------------------------------------------------------
    # Laden
    # ------------------------------------------------------------------

    def laden(self) -> Studiengang | None:
        """
        Liest den Studiengang aus der JSON-Datei.

        Gibt None zurueck, wenn noch keine Datei existiert. Die
        aufrufende Stelle kann dann Startdaten anlegen.
        """
        if not self.existiert():
            return None

        with open(self.__dateipfad, "r", encoding="utf-8") as datei:
            daten = json.load(datei)

        return self.__dict_zu_studiengang(daten)

    def __dict_zu_studiengang(self, daten: dict) -> Studiengang:
        """Baut aus dem Woerterbuch wieder die Objektstruktur auf."""
        studiengang = Studiengang(
            name=daten["name"],
            gesamt_ects=daten["gesamt_ects"],
            anzahl_module=daten["anzahl_module"],
            dauer_jahre=daten["dauer_jahre"],
            ziel_note=daten["ziel_note"],
            ziel_stunden_woche=daten["ziel_stunden_woche"],
        )

        for semester_daten in daten["semester"]:
            semester = studiengang.semester_hinzufuegen(
                nummer=semester_daten["nummer"],
                start_datum=date.fromisoformat(semester_daten["start_datum"]),
                end_datum=date.fromisoformat(semester_daten["end_datum"]),
            )
            for modul_daten in semester_daten["module"]:
                self.__modul_aufbauen(semester, modul_daten)

        for lerneinheit_daten in daten["lerneinheiten"]:
            studiengang.stunden_erfassen(
                kalender_woche=lerneinheit_daten["kalender_woche"],
                jahr=lerneinheit_daten["jahr"],
                stunden=lerneinheit_daten["stunden"],
            )

        return studiengang

    def __modul_aufbauen(self, semester: Semester, modul_daten: dict) -> None:
        """Legt ein Modul im Semester an und stellt seinen Zustand wieder her."""
        pruefung_daten = modul_daten["pruefungsleistung"]

        # Aus dem gespeicherten Namen wird wieder ein Enum-Wert.
        art = PruefungsArt[pruefung_daten["art"]]
        modul = semester.modul_hinzufuegen(
            name=modul_daten["name"],
            ects=modul_daten["ects"],
            art=art,
        )

        # Note und Datum nur eintragen, wenn die Pruefung abgelegt wurde.
        if pruefung_daten["note"] is not None:
            modul.note_eintragen(
                note=pruefung_daten["note"],
                datum=date.fromisoformat(pruefung_daten["datum"]),
            )

        # Der gespeicherte Status wird zuletzt gesetzt, weil das Eintragen
        # der Note den Status selbst veraendert haette.
        modul.set_status(ModulStatus[modul_daten["status"]])
