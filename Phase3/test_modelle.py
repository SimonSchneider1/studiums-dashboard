"""
Kleines Testprogramm fuer das Datenmodell.

Es legt einen Studiengang mit einem Semester und zwei Modulen an,
traegt eine Note und Lernstunden ein und gibt alles auf der
Kommandozeile aus.
"""

from datetime import date

from modelle import ModulStatus, PruefungsArt, Studiengang

# Studiengang anlegen
studiengang = Studiengang(
    name="Angewandte Künstliche Intelligenz",
    gesamt_ects=180,
    anzahl_module=36,
    dauer_jahre=4,
    ziel_note=1.9,
    ziel_stunden_woche=20,
)

# Erstes Semester mit zwei Modulen
semester1 = studiengang.semester_hinzufuegen(
    nummer=1,
    start_datum=date(2025, 9, 1),
    end_datum=date(2026, 2, 28),
)
semester1.modul_hinzufuegen("Artificial Intelligence", 5, PruefungsArt.KLAUSUR)
semester1.modul_hinzufuegen("Mathematik: Analysis", 5, PruefungsArt.KLAUSUR)

# Eine Note eintragen
modul = semester1.modul_finden("Artificial Intelligence")
modul.note_eintragen(1.3, date(2026, 1, 15))

# Lernstunden fuer zwei Wochen erfassen
studiengang.stunden_erfassen(kalender_woche=20, jahr=2026, stunden=18.5)
studiengang.stunden_erfassen(kalender_woche=21, jahr=2026, stunden=22.0)

# Ausgabe
print("Studiengang:", studiengang.get_name())
print("Zielnote:", studiengang.get_ziel_note())
print("Gesamt-ECTS:", studiengang.get_gesamt_ects())
print()

for semester in studiengang.get_semester():
    print("Semester", semester.get_nummer(), "-", semester.gesamt_ects(), "ECTS")
    for m in semester.get_module():
        pruefung = m.get_pruefungsleistung()
        if pruefung.ist_bewertet():
            note = pruefung.get_note()
        else:
            note = "-"
        print(
            "  ",
            m.get_name(),
            "|",
            m.get_ects(),
            "ECTS |",
            m.get_status().value,
            "| Note:",
            note,
            "|",
            pruefung.get_art().value,
        )

print()
print("Erfasste Lernwochen:")
for lerneinheit in studiengang.get_lerneinheiten():
    print(
        "   KW",
        lerneinheit.get_kalender_woche(),
        "/",
        lerneinheit.get_jahr(),
        "->",
        lerneinheit.get_stunden(),
        "Stunden",
    )

# Test der Fehlerpruefung
print()
try:
    modul.note_eintragen(6.0, date(2026, 1, 15))
except ValueError as fehler:
    print("Fehler korrekt abgefangen:", fehler)

# Test des ueberschreibenden Verhaltens bei Lernstunden
studiengang.stunden_erfassen(kalender_woche=20, jahr=2026, stunden=25.0)
print("Anzahl Lernwochen nach erneutem Eintrag für KW 20:", len(studiengang.get_lerneinheiten()))
