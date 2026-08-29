"""
Datenmodell des Studiums-Dashboards.

Diese Datei enthaelt die Entity-Klassen aus dem UML-Klassendiagramm
(Studiengang, Semester, Modul, Pruefungsleistung, Lerneinheit)
sowie die beiden Enumerationen ModulStatus und PruefungsArt.

Die Beziehungen zwischen den Klassen sind Kompositionen. Das bedeutet:
Ein enthaltenes Objekt existiert nur im Kontext seines uebergeordneten
Objekts und wird zusammen mit ihm geloescht.
"""

from datetime import date
from enum import Enum


class ModulStatus(Enum):
    """
    Moegliche Bearbeitungszustaende eines Moduls.

    Durch die Verwendung einer Enumeration sind nur diese drei Werte
    moeglich. Ein Tippfehler wuerde sofort zu einem Fehler fuehren.
    """

    BESTANDEN = "Bestanden"
    LAUFEND = "Laufend"
    AUSSTEHEND = "Ausstehend"


class PruefungsArt(Enum):
    """Pruefungsformen, die an der IU zum Einsatz kommen."""

    KLAUSUR = "Klausur"
    PORTFOLIO = "Portfolio"
    HAUSARBEIT = "Hausarbeit"
    SEMINARARBEIT = "Seminararbeit"
    FALLSTUDIE = "Fallstudie"
    PROJEKTBERICHT = "Projektbericht"
    ADVANCED_WORKBOOK = "Advanced Workbook"
    FACHPRAESENTATION = "Fachpräsentation"
    PROJEKTPRAESENTATION = "Projektpräsentation"


class Pruefungsleistung:
    """
    Die Pruefungsleistung eines Moduls.

    Jedes Modul hat genau eine Pruefungsleistung. Solange die Pruefung
    noch nicht abgelegt wurde, sind Note und Datum leer (None).
    """

    def __init__(self, art: PruefungsArt) -> None:
        self.__art: PruefungsArt = art
        self.__note: float | None = None
        self.__datum: date | None = None

    def get_art(self) -> PruefungsArt:
        return self.__art

    def get_note(self) -> float | None:
        return self.__note

    def get_datum(self) -> date | None:
        return self.__datum

    def note_eintragen(self, note: float, datum: date) -> None:
        """
        Traegt das Ergebnis der Pruefung ein.

        Die Note wird geprueft, damit keine unmoeglichen Werte
        in die Daten gelangen.
        """
        if note < 1.0 or note > 5.0:
            raise ValueError("Die Note muss zwischen 1,0 und 5,0 liegen.")
        self.__note = note
        self.__datum = datum

    def ist_bewertet(self) -> bool:
        """Gibt True zurueck, wenn bereits eine Note eingetragen wurde."""
        return self.__note is not None


class Modul:
    """
    Ein Modul des Studiengangs.

    Das Modul erzeugt seine Pruefungsleistung im Konstruktor selbst.
    Damit endet die Lebensdauer der Pruefungsleistung mit der des Moduls,
    was der Komposition im Klassendiagramm entspricht.
    """

    def __init__(self, name: str, ects: int, art: PruefungsArt) -> None:
        self.__name: str = name
        self.__ects: int = ects
        self.__status: ModulStatus = ModulStatus.AUSSTEHEND
        self.__pruefungsleistung: Pruefungsleistung = Pruefungsleistung(art)

    def get_name(self) -> str:
        return self.__name

    def get_ects(self) -> int:
        return self.__ects

    def get_status(self) -> ModulStatus:
        return self.__status

    def get_pruefungsleistung(self) -> Pruefungsleistung:
        return self.__pruefungsleistung

    def set_status(self, status: ModulStatus) -> None:
        self.__status = status

    def note_eintragen(self, note: float, datum: date) -> None:
        """
        Traegt eine Note ein und setzt das Modul auf bestanden.

        Ab einer Note schlechter als 4,0 gilt das Modul als nicht
        bestanden und bleibt deshalb im Zustand LAUFEND.
        """
        self.__pruefungsleistung.note_eintragen(note, datum)
        if note <= 4.0:
            self.__status = ModulStatus.BESTANDEN
        else:
            self.__status = ModulStatus.LAUFEND

    def ist_bestanden(self) -> bool:
        return self.__status == ModulStatus.BESTANDEN


class Semester:
    """
    Ein Semester des Studiengangs.

    Das Semester haelt seine Module in einer Liste. Es erzeugt die
    Module selbst, sodass sie nur in seinem Kontext existieren.
    """

    def __init__(self, nummer: int, start_datum: date, end_datum: date) -> None:
        self.__nummer: int = nummer
        self.__start_datum: date = start_datum
        self.__end_datum: date = end_datum
        self.__module: list[Modul] = []

    def get_nummer(self) -> int:
        return self.__nummer

    def get_start_datum(self) -> date:
        return self.__start_datum

    def get_end_datum(self) -> date:
        return self.__end_datum

    def get_module(self) -> list[Modul]:
        return self.__module

    def modul_hinzufuegen(self, name: str, ects: int, art: PruefungsArt) -> Modul:
        """Legt ein neues Modul an und gibt es zurueck."""
        modul = Modul(name, ects, art)
        self.__module.append(modul)
        return modul

    def modul_finden(self, name: str) -> Modul | None:
        """Sucht ein Modul anhand seines Namens."""
        for modul in self.__module:
            if modul.get_name() == name:
                return modul
        return None

    def gesamt_ects(self) -> int:
        """Summe der ECTS aller Module dieses Semesters."""
        summe = 0
        for modul in self.__module:
            summe = summe + modul.get_ects()
        return summe


class Lerneinheit:
    """
    Die Lernzeit einer einzelnen Kalenderwoche.

    Die Lerneinheit haengt am Studiengang und nicht am Modul, weil in
    der Praxis oft fuer mehrere Module gleichzeitig gelernt wird.
    """

    def __init__(self, kalender_woche: int, jahr: int, stunden: float) -> None:
        self.__kalender_woche: int = kalender_woche
        self.__jahr: int = jahr
        self.__stunden: float = stunden

    def get_kalender_woche(self) -> int:
        return self.__kalender_woche

    def get_jahr(self) -> int:
        return self.__jahr

    def get_stunden(self) -> float:
        return self.__stunden

    def set_stunden(self, stunden: float) -> None:
        if stunden < 0:
            raise ValueError("Die Stundenzahl darf nicht negativ sein.")
        self.__stunden = stunden


class Studiengang:
    """
    Der Studiengang als oberstes Objekt des Datenmodells.

    Ueber den Studiengang sind alle weiteren Daten erreichbar, weil
    Semester und Lerneinheiten in Kompositionen an ihm haengen.
    """

    def __init__(
        self,
        name: str,
        gesamt_ects: int,
        anzahl_module: int,
        dauer_jahre: int,
        ziel_note: float,
        ziel_stunden_woche: float,
    ) -> None:
        self.__name: str = name
        self.__gesamt_ects: int = gesamt_ects
        self.__anzahl_module: int = anzahl_module
        self.__dauer_jahre: int = dauer_jahre
        self.__ziel_note: float = ziel_note
        self.__ziel_stunden_woche: float = ziel_stunden_woche
        self.__semester: list[Semester] = []
        self.__lerneinheiten: list[Lerneinheit] = []

    def get_name(self) -> str:
        return self.__name

    def get_gesamt_ects(self) -> int:
        return self.__gesamt_ects

    def get_anzahl_module(self) -> int:
        return self.__anzahl_module

    def get_dauer_jahre(self) -> int:
        return self.__dauer_jahre

    def get_ziel_note(self) -> float:
        return self.__ziel_note

    def get_ziel_stunden_woche(self) -> float:
        return self.__ziel_stunden_woche

    def get_semester(self) -> list[Semester]:
        return self.__semester

    def get_lerneinheiten(self) -> list[Lerneinheit]:
        return self.__lerneinheiten

    def semester_hinzufuegen(
        self, nummer: int, start_datum: date, end_datum: date
    ) -> Semester:
        """Legt ein neues Semester an und gibt es zurueck."""
        semester = Semester(nummer, start_datum, end_datum)
        self.__semester.append(semester)
        return semester

    def semester_finden(self, nummer: int) -> Semester | None:
        """Sucht ein Semester anhand seiner Nummer."""
        for semester in self.__semester:
            if semester.get_nummer() == nummer:
                return semester
        return None

    def stunden_erfassen(
        self, kalender_woche: int, jahr: int, stunden: float
    ) -> Lerneinheit:
        """
        Traegt die Lernstunden einer Kalenderwoche ein.

        Existiert fuer die Woche bereits ein Eintrag, wird dieser
        ueberschrieben, damit pro Woche nur ein Wert gespeichert wird.
        """
        for lerneinheit in self.__lerneinheiten:
            if (
                lerneinheit.get_kalender_woche() == kalender_woche
                and lerneinheit.get_jahr() == jahr
            ):
                lerneinheit.set_stunden(stunden)
                return lerneinheit

        lerneinheit = Lerneinheit(kalender_woche, jahr, stunden)
        self.__lerneinheiten.append(lerneinheit)
        return lerneinheit

    def alle_module(self) -> list[Modul]:
        """Sammelt die Module aller Semester in einer gemeinsamen Liste."""
        module: list[Modul] = []
        for semester in self.__semester:
            for modul in semester.get_module():
                module.append(modul)
        return module
