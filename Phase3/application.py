"""
Einstiegspunkt der Anwendung.

Die Application erzeugt beim Start alle Bestandteile des Programms
und verbindet sie miteinander. Zuerst wird der DatenSpeicher angelegt
und der Studiengang geladen. Gibt es noch keine Datendatei, werden
Startdaten erzeugt, damit das Dashboard nicht leer ist.

Danach entstehen KennzahlenRechner, Controller und Oberflaeche. Weil
sich Controller und Oberflaeche gegenseitig brauchen, bekommt der
Controller die Oberflaeche erst nachtraeglich.
"""

import os
from datetime import date

from controller import DashboardController
from datenspeicher import DatenSpeicher
from kennzahlen import KennzahlenRechner
from modelle import ModulStatus, PruefungsArt, Studiengang
from view import DashboardView

# Die Datendatei soll immer neben dem Programm liegen. Sonst landet sie
# in dem Ordner, aus dem das Programm gerade gestartet wurde, und wird
# beim naechsten Start nicht wiedergefunden.
PROGRAMM_ORDNER = os.path.dirname(os.path.abspath(__file__))
STANDARD_DATEI = os.path.join(PROGRAMM_ORDNER, "daten.json")


class Application:
    """Startet das Studiums-Dashboard."""

    def __init__(self, dateipfad: str = STANDARD_DATEI) -> None:
        self.__datenspeicher = DatenSpeicher(dateipfad)
        self.__studiengang: Studiengang | None = None

    def get_studiengang(self) -> Studiengang | None:
        return self.__studiengang

    def start(self) -> None:
        """Baut die Anwendung auf und oeffnet das Fenster."""
        studiengang = self.__datenspeicher.laden()

        if studiengang is None:
            studiengang = self.__startdaten_anlegen()
            self.__datenspeicher.speichern(studiengang)

        self.__studiengang = studiengang

        rechner = KennzahlenRechner(studiengang)
        controller = DashboardController(studiengang, self.__datenspeicher)
        view = DashboardView(controller, rechner)

        # Jetzt erst kennt der Controller die Oberflaeche.
        controller.set_view(view)

        view.starten()

    # ------------------------------------------------------------
    # Startdaten
    # ------------------------------------------------------------

    def __startdaten_anlegen(self) -> Studiengang:
        """
        Legt den Studiengang mit meinem aktuellen Stand an.

        Diese Daten werden nur beim allerersten Start verwendet.
        Danach steht alles in der Datei daten.json und wird ueber
        die Schaltflaechen im Dashboard weitergepflegt.
        """
        studiengang = Studiengang(
            name="Angewandte Künstliche Intelligenz",
            gesamt_ects=180,
            anzahl_module=36,
            dauer_jahre=4,
            ziel_note=1.9,
            ziel_stunden_woche=20,
        )

        # Die Semester lege ich mit ihren Zeitraeumen an.
        semester1 = studiengang.semester_hinzufuegen(
            1, date(2025, 9, 1), date(2026, 2, 28)
        )
        semester2 = studiengang.semester_hinzufuegen(
            2, date(2026, 3, 1), date(2026, 8, 31)
        )
        semester3 = studiengang.semester_hinzufuegen(
            3, date(2026, 9, 1), date(2027, 2, 28)
        )
        semester4 = studiengang.semester_hinzufuegen(
            4, date(2027, 3, 1), date(2027, 8, 31)
        )
        semester5 = studiengang.semester_hinzufuegen(
            5, date(2027, 9, 1), date(2028, 2, 29)
        )

        # ----- Semester 1: abgeschlossen -----

        # Module mit Note. Die Liste enthaelt Name, ECTS, Pruefungsform,
        # Note und Pruefungsdatum.
        mit_note = [
            (
                "Einführung in das wissenschaftliche Arbeiten für IT und Technik",
                5,
                PruefungsArt.ADVANCED_WORKBOOK,
                1.3,
                date(2025, 11, 14),
            ),
            (
                "Einführung in die Programmierung mit Python",
                5,
                PruefungsArt.KLAUSUR,
                2.0,
                date(2025, 12, 5),
            ),
            (
                "Artificial Intelligence",
                5,
                PruefungsArt.KLAUSUR,
                1.3,
                date(2026, 1, 16),
            ),
            (
                "Mathematik: Analysis",
                5,
                PruefungsArt.KLAUSUR,
                4.0,
                date(2026, 2, 6),
            ),
        ]
        for name, ects, art, note, pruefungsdatum in mit_note:
            modul = semester1.modul_hinzufuegen(name, ects, art)
            modul.note_eintragen(note, pruefungsdatum)

        # Anerkannte Module. Sie sind bestanden, haben aber keine Note
        # und zaehlen deshalb nicht in den Notendurchschnitt.
        anerkannt = [
            ("Studium Generale I", 5, PruefungsArt.ADVANCED_WORKBOOK),
            ("Studium Generale II", 5, PruefungsArt.ADVANCED_WORKBOOK),
            ("Kollaboratives Arbeiten", 5, PruefungsArt.PORTFOLIO),
        ]
        for name, ects, art in anerkannt:
            modul = semester1.modul_hinzufuegen(name, ects, art)
            modul.set_status(ModulStatus.BESTANDEN)

        # ----- Semester 2: teils laufend, teils geplant -----

        laufend = [
            (
                "Projekt: Objektorientierte und funktionale Programmierung mit Python",
                5,
                PruefungsArt.PORTFOLIO,
            ),
            ("Mathematik: Lineare Algebra", 5, PruefungsArt.KLAUSUR),
        ]
        for name, ects, art in laufend:
            modul = semester2.modul_hinzufuegen(name, ects, art)
            modul.set_status(ModulStatus.LAUFEND)

        # ----- Geplante Module der kommenden Semester -----

        # Neue Module haben von sich aus den Status AUSSTEHEND.
        # Deshalb reicht es hier, sie anzulegen.
        geplant_semester2 = [
            ("Statistik: Wahrscheinlichkeit und deskriptive Statistik", 5, PruefungsArt.KLAUSUR),
            ("Statistik: Induktive Statistik", 5, PruefungsArt.KLAUSUR),
            ("Cloud Computing", 5, PruefungsArt.KLAUSUR),
            ("Projekt: Cloud Programming", 5, PruefungsArt.PORTFOLIO),
        ]
        for name, ects, art in geplant_semester2:
            semester2.modul_hinzufuegen(name, ects, art)

        geplant_semester3 = [
            ("Maschinelles Lernen: Supervised Learning", 5, PruefungsArt.KLAUSUR),
            (
                "Maschinelles Lernen: Unsupervised Learning und Feature Engineering",
                5,
                PruefungsArt.KLAUSUR,
            ),
            ("Neuronale Netze und Deep Learning", 5, PruefungsArt.KLAUSUR),
            ("Einführung in Computer Vision", 5, PruefungsArt.KLAUSUR),
            ("Projekt: Computer Vision", 5, PruefungsArt.PORTFOLIO),
        ]
        for name, ects, art in geplant_semester3:
            semester3.modul_hinzufuegen(name, ects, art)

        geplant_semester4 = [
            ("Einführung in das Reinforcement Learning", 5, PruefungsArt.KLAUSUR),
            ("Einführung in Datenschutz und IT-Sicherheit", 5, PruefungsArt.KLAUSUR),
            ("Ethische und rechtliche Aspekte in der KI", 5, PruefungsArt.KLAUSUR),
            ("Einführung in NLP", 5, PruefungsArt.KLAUSUR),
            ("Projekt: NLP", 5, PruefungsArt.PORTFOLIO),
        ]
        for name, ects, art in geplant_semester4:
            semester4.modul_hinzufuegen(name, ects, art)

        geplant_semester5 = [
            ("Projekt: Edge AI", 5, PruefungsArt.PORTFOLIO),
            ("Seminar: Ethische Innovation", 5, PruefungsArt.SEMINARARBEIT),
        ]
        for name, ects, art in geplant_semester5:
            semester5.modul_hinzufuegen(name, ects, art)

        # Lernstunden der laufenden Woche als Startwert
        heute = date.today().isocalendar()
        studiengang.stunden_erfassen(heute.week, heute.year, 16.0)

        return studiengang
