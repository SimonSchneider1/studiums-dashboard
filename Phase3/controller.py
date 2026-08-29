"""
Verarbeitung der Benutzereingaben.

Der Controller nimmt die Eingaben entgegen, die ueber die Oberflaeche
gemacht werden, prueft sie, aendert die Daten im Studiengang und laesst
den DatenSpeicher die Aenderung sichern. Anschliessend fordert er die
Oberflaeche zum Neuzeichnen auf.

Durch diese Trennung weiss die Oberflaeche nur, wie etwas dargestellt
wird, und der Controller nur, was bei einer Eingabe passieren soll.
"""

from datetime import date, timedelta

from datenspeicher import DatenSpeicher
from modelle import Modul, ModulStatus, PruefungsArt, Semester, Studiengang

# Ein Semester dauert an der IU ungefaehr ein halbes Jahr. Der Wert wird
# verwendet, um die Zeitraeume neuer Semester automatisch zu berechnen.
TAGE_PRO_SEMESTER = 182


class DashboardController:
    """Verarbeitet Benutzereingaben und haelt die Daten aktuell."""

    def __init__(
        self, studiengang: Studiengang, datenspeicher: DatenSpeicher
    ) -> None:
        self.__studiengang: Studiengang = studiengang
        self.__datenspeicher: DatenSpeicher = datenspeicher
        # Die Oberflaeche wird erst nach dem Controller erzeugt und
        # deshalb spaeter nachgereicht. Auf eine Typangabe wird hier
        # verzichtet, weil sich Controller und Oberflaeche sonst
        # gegenseitig importieren muessten.
        self.__view = None

    def set_view(self, view) -> None:
        """Reicht die Oberflaeche nach, damit sie aktualisiert werden kann."""
        self.__view = view

    def get_studiengang(self) -> Studiengang:
        """Gibt den Studiengang zurueck, damit die Oberflaeche ihn anzeigen kann."""
        return self.__studiengang

    # ------------------------------------------------------------------
    # Aktionen der drei Schaltflaechen
    # ------------------------------------------------------------------

    def modul_hinzufuegen(
        self,
        semester_nummer: int,
        name: str,
        ects: int,
        art: PruefungsArt,
    ) -> Modul:
        """
        Legt ein neues Modul an.

        Existiert das angegebene Semester noch nicht, wird es
        automatisch erzeugt.
        """
        name = name.strip()

        if name == "":
            raise ValueError("Bitte einen Modulnamen eingeben.")

        if ects <= 0:
            raise ValueError("Die ECTS-Zahl muss groesser als 0 sein.")

        if semester_nummer <= 0:
            raise ValueError("Die Semesternummer muss groesser als 0 sein.")

        if self.__modul_existiert(name):
            raise ValueError(f"Das Modul '{name}' ist bereits vorhanden.")

        semester = self.__semester_holen(semester_nummer)
        modul = semester.modul_hinzufuegen(name, ects, art)

        self.__speichern_und_aktualisieren()
        return modul

    def note_eintragen(self, modul_name: str, note: float, datum: date) -> None:
        """Traegt das Ergebnis einer Pruefungsleistung ein."""
        modul = self.__modul_suchen(modul_name)
        if modul is None:
            raise ValueError(f"Das Modul '{modul_name}' wurde nicht gefunden.")

        # Die Pruefung der Notenspanne uebernimmt das Datenmodell selbst.
        modul.note_eintragen(note, datum)

        self.__speichern_und_aktualisieren()

    def stunden_eintragen(
        self, kalender_woche: int, jahr: int, stunden: float
    ) -> None:
        """Erfasst die Lernstunden einer Kalenderwoche."""
        if kalender_woche < 1 or kalender_woche > 53:
            raise ValueError("Die Kalenderwoche muss zwischen 1 und 53 liegen.")

        if stunden < 0:
            raise ValueError("Die Stundenzahl darf nicht negativ sein.")

        if stunden > 168:
            raise ValueError("Eine Woche hat nur 168 Stunden.")

        self.__studiengang.stunden_erfassen(kalender_woche, jahr, stunden)

        self.__speichern_und_aktualisieren()

    def status_setzen(self, modul_name: str, status: ModulStatus) -> None:
        """Aendert den Bearbeitungszustand eines Moduls."""
        modul = self.__modul_suchen(modul_name)
        if modul is None:
            raise ValueError(f"Das Modul '{modul_name}' wurde nicht gefunden.")

        modul.set_status(status)

        self.__speichern_und_aktualisieren()

    # ------------------------------------------------------------------
    # Interne Hilfsmethoden
    # ------------------------------------------------------------------

    def __speichern_und_aktualisieren(self) -> None:
        """Sichert die Daten und laesst die Oberflaeche neu zeichnen."""
        self.__datenspeicher.speichern(self.__studiengang)

        # Beim Testen ohne Oberflaeche ist keine View gesetzt.
        if self.__view is not None:
            self.__view.aktualisiere()

    def __modul_suchen(self, name: str) -> Modul | None:
        """Sucht ein Modul ueber alle Semester hinweg."""
        for modul in self.__studiengang.alle_module():
            if modul.get_name() == name:
                return modul
        return None

    def __modul_existiert(self, name: str) -> bool:
        return self.__modul_suchen(name) is not None

    def __semester_holen(self, nummer: int) -> Semester:
        """
        Gibt das Semester mit dieser Nummer zurueck.

        Wenn es das Semester noch nicht gibt, lege ich es an. Die
        Zeitraeume rechne ich vom ersten Semester aus hoch, damit ich
        sie nicht jedes Mal von Hand eingeben muss.
        """
        semester = self.__studiengang.semester_finden(nummer)
        if semester is not None:
            return semester

        semester_liste = self.__studiengang.get_semester()
        if len(semester_liste) == 0:
            beginn = date.today()
        else:
            beginn = semester_liste[0].get_start_datum()

        start = beginn + timedelta(days=TAGE_PRO_SEMESTER * (nummer - 1))
        ende = start + timedelta(days=TAGE_PRO_SEMESTER - 1)

        return self.__studiengang.semester_hinzufuegen(
            nummer=nummer,
            start_datum=start,
            end_datum=ende,
        )
