"""
Testprogramm fuer den DatenSpeicher.

Es legt einen Studiengang an, speichert ihn in eine JSON-Datei,
liest ihn anschliessend wieder ein und vergleicht die Ergebnisse.
"""

from datetime import date

from datenspeicher import DatenSpeicher
from modelle import ModulStatus, PruefungsArt, Studiengang

# ----------------------------------------------------------------------
# Studiengang aufbauen
# ----------------------------------------------------------------------

studiengang = Studiengang(
    name="Angewandte Künstliche Intelligenz",
    gesamt_ects=180,
    anzahl_module=36,
    dauer_jahre=4,
    ziel_note=1.9,
    ziel_stunden_woche=20,
)

semester1 = studiengang.semester_hinzufuegen(
    nummer=1,
    start_datum=date(2025, 9, 1),
    end_datum=date(2026, 2, 28),
)
semester1.modul_hinzufuegen("Artificial Intelligence", 5, PruefungsArt.KLAUSUR)
semester1.modul_hinzufuegen("Mathematik: Analysis", 5, PruefungsArt.KLAUSUR)
semester1.modul_hinzufuegen(
    "OOP mit Python", 5, PruefungsArt.PORTFOLIO
)

modul = semester1.modul_finden("Artificial Intelligence")
modul.note_eintragen(1.3, date(2026, 1, 15))

laufendes_modul = semester1.modul_finden("OOP mit Python")
laufendes_modul.set_status(ModulStatus.LAUFEND)

studiengang.stunden_erfassen(kalender_woche=20, jahr=2026, stunden=18.5)
studiengang.stunden_erfassen(kalender_woche=21, jahr=2026, stunden=22.0)

# ----------------------------------------------------------------------
# Speichern
# ----------------------------------------------------------------------

speicher = DatenSpeicher("test_daten.json")
speicher.speichern(studiengang)
print("Gespeichert in:", speicher.get_dateipfad())

# ----------------------------------------------------------------------
# Laden
# ----------------------------------------------------------------------

geladen = speicher.laden()
print("Geladen:", geladen.get_name())
print()

# ----------------------------------------------------------------------
# Vergleich der Werte vor und nach dem Speichern
# ----------------------------------------------------------------------

print("Zielnote:", geladen.get_ziel_note())
print("Anzahl Semester:", len(geladen.get_semester()))
print("Anzahl Module:", len(geladen.alle_module()))
print("Anzahl Lernwochen:", len(geladen.get_lerneinheiten()))
print()

for semester in geladen.get_semester():
    print("Semester", semester.get_nummer())
    print("   Start:", semester.get_start_datum())
    print("   Ende: ", semester.get_end_datum())
    for m in semester.get_module():
        pruefung = m.get_pruefungsleistung()
        if pruefung.ist_bewertet():
            note = pruefung.get_note()
            datum = pruefung.get_datum()
        else:
            note = "-"
            datum = "-"
        print(
            "  ",
            m.get_name(),
            "|",
            m.get_status().value,
            "| Note:",
            note,
            "| am:",
            datum,
            "|",
            pruefung.get_art().value,
        )

print()
for lerneinheit in geladen.get_lerneinheiten():
    print(
        "   KW",
        lerneinheit.get_kalender_woche(),
        "->",
        lerneinheit.get_stunden(),
        "Stunden",
    )

# ----------------------------------------------------------------------
# Pruefung, ob die Datentypen korrekt wiederhergestellt wurden
# ----------------------------------------------------------------------

print()
erstes_modul = geladen.alle_module()[0]
print("Status ist ein Enum:", isinstance(erstes_modul.get_status(), ModulStatus))
print(
    "Art ist ein Enum:",
    isinstance(erstes_modul.get_pruefungsleistung().get_art(), PruefungsArt),
)
print(
    "Startdatum ist ein Datum:",
    isinstance(geladen.get_semester()[0].get_start_datum(), date),
)

# ----------------------------------------------------------------------
# Verhalten, wenn noch keine Datei existiert
# ----------------------------------------------------------------------

print()
leerer_speicher = DatenSpeicher("gibt_es_nicht.json")
print("Laden ohne Datei ergibt:", leerer_speicher.laden())
