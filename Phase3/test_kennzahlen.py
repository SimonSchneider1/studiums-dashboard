"""
Testprogramm fuer den KennzahlenRechner.

Ich baue drei Beispiele auf und schaue, ob die Ampel jeweils die
richtige Farbe liefert.
"""

from datetime import date

from kennzahlen import KennzahlenRechner
from modelle import ModulStatus, PruefungsArt, Studiengang


def studiengang_anlegen(gesamt_ects, anzahl_module, ziel_note):
    """Legt einen Studiengang mit einem Semester an."""
    studiengang = Studiengang(
        name="Angewandte Künstliche Intelligenz",
        gesamt_ects=gesamt_ects,
        anzahl_module=anzahl_module,
        dauer_jahre=4,
        ziel_note=ziel_note,
        ziel_stunden_woche=20,
    )
    studiengang.semester_hinzufuegen(
        nummer=1,
        start_datum=date(2025, 9, 1),
        end_datum=date(2026, 2, 28),
    )
    return studiengang


# ----------------------------------------------------------------
# Fall 1: gute Noten, Ziel wird erreicht
# ----------------------------------------------------------------

studiengang = studiengang_anlegen(180, 36, 1.9)
semester = studiengang.get_semester()[0]
semester.modul_hinzufuegen("Artificial Intelligence", 5, PruefungsArt.KLAUSUR)
semester.modul_hinzufuegen("Mathematik: Analysis", 5, PruefungsArt.KLAUSUR)
semester.modul_hinzufuegen("OOP mit Python", 5, PruefungsArt.PORTFOLIO)

semester.modul_finden("Artificial Intelligence").note_eintragen(
    1.3, date(2026, 1, 15)
)
semester.modul_finden("Mathematik: Analysis").note_eintragen(1.7, date(2026, 2, 10))
semester.modul_finden("OOP mit Python").set_status(ModulStatus.LAUFEND)

heute = date.today().isocalendar()
studiengang.stunden_erfassen(heute.week, heute.year, 16.0)

rechner = KennzahlenRechner(studiengang)

print("Fall 1: auf Kurs")
print("   Notendurchschnitt:", rechner.notendurchschnitt())
print("   Zielnote:", studiengang.get_ziel_note())
print("   Ampel:", rechner.noten_ampel())
print("   ECTS ist:", rechner.ects_ist(), "von", studiengang.get_gesamt_ects())
print("   ECTS soll:", rechner.ects_soll())
print("   Differenz:", rechner.ects_differenz())
print("   Module:", rechner.module_bestanden(), "von", rechner.module_gesamt())
print("   Lernstunden:", rechner.stunden_woche())
print("   Anteil am Ziel:", round(rechner.stunden_anteil() * 100), "Prozent")
print()

# ----------------------------------------------------------------
# Fall 2: Ziel verfehlt, aber noch erreichbar
# ----------------------------------------------------------------

studiengang2 = studiengang_anlegen(180, 36, 1.9)
semester2 = studiengang2.get_semester()[0]
semester2.modul_hinzufuegen("Artificial Intelligence", 5, PruefungsArt.KLAUSUR)
semester2.modul_finden("Artificial Intelligence").note_eintragen(
    2.7, date(2026, 1, 15)
)

rechner2 = KennzahlenRechner(studiengang2)

print("Fall 2: verfehlt, aber erreichbar")
print("   Notendurchschnitt:", rechner2.notendurchschnitt())
print("   Bester moeglicher Schnitt:", rechner2.bester_moeglicher_schnitt())
print("   Ampel:", rechner2.noten_ampel())
print()

# ----------------------------------------------------------------
# Fall 3: Ziel nicht mehr erreichbar
# ----------------------------------------------------------------

studiengang3 = studiengang_anlegen(20, 4, 1.5)
semester3 = studiengang3.get_semester()[0]
semester3.modul_hinzufuegen("Modul A", 5, PruefungsArt.KLAUSUR)
semester3.modul_hinzufuegen("Modul B", 5, PruefungsArt.KLAUSUR)
semester3.modul_hinzufuegen("Modul C", 5, PruefungsArt.KLAUSUR)
semester3.modul_finden("Modul A").note_eintragen(4.0, date(2026, 1, 15))
semester3.modul_finden("Modul B").note_eintragen(3.7, date(2026, 2, 10))
semester3.modul_finden("Modul C").note_eintragen(3.3, date(2026, 3, 10))

rechner3 = KennzahlenRechner(studiengang3)

print("Fall 3: nicht mehr erreichbar")
print("   Notendurchschnitt:", rechner3.notendurchschnitt())
print("   Zielnote:", studiengang3.get_ziel_note())
print("   Bester moeglicher Schnitt:", rechner3.bester_moeglicher_schnitt())
print("   Ampel:", rechner3.noten_ampel())
print()

# ----------------------------------------------------------------
# Fall 4: noch keine Daten
# ----------------------------------------------------------------

studiengang4 = studiengang_anlegen(180, 36, 1.9)
rechner4 = KennzahlenRechner(studiengang4)

print("Fall 4: leerer Studiengang")
print("   Notendurchschnitt:", rechner4.notendurchschnitt())
print("   Ampel:", rechner4.noten_ampel())
print("   Lernstunden:", rechner4.stunden_woche())
