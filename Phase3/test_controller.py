"""
Testprogramm fuer den DashboardController.

Ich lege Module an, trage Noten und Stunden ein und probiere
danach ein paar falsche Eingaben aus.

Die Oberflaeche wird hier nicht gebraucht. Der Controller kommt
damit klar, weil er nur dann ein Neuzeichnen anfordert, wenn eine
Oberflaeche gesetzt wurde.
"""

import os
from datetime import date

from controller import DashboardController
from datenspeicher import DatenSpeicher
from kennzahlen import KennzahlenRechner
from modelle import ModulStatus, PruefungsArt, Studiengang

TESTDATEI = "test_controller.json"

# Datei aus einem frueheren Testlauf loeschen
if os.path.exists(TESTDATEI):
    os.remove(TESTDATEI)

studiengang = Studiengang(
    name="Angewandte Künstliche Intelligenz",
    gesamt_ects=180,
    anzahl_module=36,
    dauer_jahre=4,
    ziel_note=1.9,
    ziel_stunden_woche=20,
)
studiengang.semester_hinzufuegen(
    nummer=1,
    start_datum=date(2025, 9, 1),
    end_datum=date(2026, 2, 28),
)

speicher = DatenSpeicher(TESTDATEI)
controller = DashboardController(studiengang, speicher)

# ----------------------------------------------------------------
# Module anlegen
# ----------------------------------------------------------------

controller.modul_hinzufuegen(1, "Artificial Intelligence", 5, PruefungsArt.KLAUSUR)
controller.modul_hinzufuegen(1, "Mathematik: Analysis", 5, PruefungsArt.KLAUSUR)
controller.modul_hinzufuegen(3, "OOP mit Python", 5, PruefungsArt.PORTFOLIO)

print("Module angelegt:", len(studiengang.alle_module()))
print("Semester vorhanden:", len(studiengang.get_semester()))
for semester in studiengang.get_semester():
    print(
        "   Semester",
        semester.get_nummer(),
        "vom",
        semester.get_start_datum(),
        "bis",
        semester.get_end_datum(),
    )
print()

# ----------------------------------------------------------------
# Noten und Stunden eintragen
# ----------------------------------------------------------------

controller.note_eintragen("Artificial Intelligence", 1.3, date(2026, 1, 15))
controller.note_eintragen("Mathematik: Analysis", 1.7, date(2026, 2, 10))
controller.status_setzen("OOP mit Python", ModulStatus.LAUFEND)

heute = date.today().isocalendar()
controller.stunden_eintragen(heute.week, heute.year, 16.0)

rechner = KennzahlenRechner(studiengang)
print("Notendurchschnitt:", rechner.notendurchschnitt())
print("Ampel:", rechner.noten_ampel())
print("ECTS ist:", rechner.ects_ist(), "| soll:", rechner.ects_soll())
print("Lernstunden diese Woche:", rechner.stunden_woche())
print("Datei wurde angelegt:", speicher.existiert())
print()

# ----------------------------------------------------------------
# Falsche Eingaben
# ----------------------------------------------------------------

print("Fehlerbehandlung:")

try:
    controller.modul_hinzufuegen(1, "   ", 5, PruefungsArt.KLAUSUR)
except ValueError as fehler:
    print("   leerer Name ->", fehler)

try:
    controller.modul_hinzufuegen(1, "Neues Modul", 0, PruefungsArt.KLAUSUR)
except ValueError as fehler:
    print("   ECTS gleich 0 ->", fehler)

try:
    controller.modul_hinzufuegen(1, "OOP mit Python", 5, PruefungsArt.KLAUSUR)
except ValueError as fehler:
    print("   doppelter Name ->", fehler)

try:
    controller.note_eintragen("Gibt es nicht", 1.0, date(2026, 1, 1))
except ValueError as fehler:
    print("   unbekanntes Modul ->", fehler)

try:
    controller.note_eintragen("OOP mit Python", 6.0, date(2026, 1, 1))
except ValueError as fehler:
    print("   Note 6,0 ->", fehler)

try:
    controller.stunden_eintragen(60, 2026, 10.0)
except ValueError as fehler:
    print("   Kalenderwoche 60 ->", fehler)

try:
    controller.stunden_eintragen(20, 2026, 200.0)
except ValueError as fehler:
    print("   200 Stunden ->", fehler)

print()

# ----------------------------------------------------------------
# Wurden die Daten wirklich gespeichert?
# ----------------------------------------------------------------

neu_geladen = DatenSpeicher(TESTDATEI).laden()
print("Nach dem Neuladen:")
print("   Module:", len(neu_geladen.alle_module()))
print("   Anzahl Module gesamt:", neu_geladen.get_anzahl_module())
print("   Zielstunden:", neu_geladen.get_ziel_stunden_woche())

erstes = neu_geladen.alle_module()[0]
print(
    "   Erstes Modul:",
    erstes.get_name(),
    "|",
    erstes.get_status().value,
    "| Note:",
    erstes.get_pruefungsleistung().get_note(),
)
