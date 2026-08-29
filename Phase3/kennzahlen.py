"""
Berechnung der Kennzahlen fuer das Dashboard.

Hier stehen die Rechnungen zu meinen drei Zielen:
Notendurchschnitt, Studienfortschritt in ECTS und Lernstunden.

Die Klasse benutzt den Studiengang, weiss aber nichts von der
Oberflaeche. Dadurch kann ich die Anzeige aendern, ohne die
Rechnungen anzufassen.
"""

from datetime import date

from modelle import ModulStatus, Studiengang


class KennzahlenRechner:
    """Berechnet die Kennzahlen eines Studiengangs."""

    def __init__(self, studiengang: Studiengang) -> None:
        self.__studiengang = studiengang

    # ------------------------------------------------------------
    # Ziel 1: Notendurchschnitt
    # ------------------------------------------------------------

    def notendurchschnitt(self) -> float | None:
        """
        Berechnet den Notendurchschnitt.

        Die Noten werden mit den ECTS gewichtet, weil ein groesseres
        Modul auch staerker zaehlen soll. Solange es keine Note gibt,
        wird None zurueckgegeben.
        """
        summe = 0.0
        ects = 0

        for modul in self.__studiengang.alle_module():
            pruefung = modul.get_pruefungsleistung()
            if pruefung.ist_bewertet():
                summe = summe + pruefung.get_note() * modul.get_ects()
                ects = ects + modul.get_ects()

        if ects == 0:
            return None

        return round(summe / ects, 2)

    def bester_moeglicher_schnitt(self) -> float:
        """
        Rechnet aus, welcher Schnitt im besten Fall noch moeglich ist.

        Dafuer nehme ich an, dass alle offenen Module mit 1,0
        abgeschlossen werden.
        """
        summe = 0.0
        bewertete_ects = 0

        for modul in self.__studiengang.alle_module():
            pruefung = modul.get_pruefungsleistung()
            if pruefung.ist_bewertet():
                summe = summe + pruefung.get_note() * modul.get_ects()
                bewertete_ects = bewertete_ects + modul.get_ects()

        gesamt_ects = self.__studiengang.get_gesamt_ects()
        offene_ects = gesamt_ects - bewertete_ects
        if offene_ects < 0:
            offene_ects = 0

        return round((summe + offene_ects * 1.0) / gesamt_ects, 2)

    def noten_ampel(self) -> str:
        """
        Gibt zurueck, welche Farbe die Note bekommen soll.

        gruen = Ziel wird gerade erreicht
        gelb  = Ziel verfehlt, aber noch erreichbar
        rot   = Ziel rechnerisch nicht mehr erreichbar
        """
        durchschnitt = self.notendurchschnitt()
        ziel = self.__studiengang.get_ziel_note()

        if durchschnitt is None:
            return "gruen"

        if durchschnitt <= ziel:
            return "gruen"

        if self.bester_moeglicher_schnitt() <= ziel:
            return "gelb"

        return "rot"

    # ------------------------------------------------------------
    # Ziel 2: Studienfortschritt
    # ------------------------------------------------------------

    def ects_ist(self) -> int:
        """Zaehlt die ECTS aller bestandenen Module zusammen."""
        summe = 0
        for modul in self.__studiengang.alle_module():
            if modul.get_status() == ModulStatus.BESTANDEN:
                summe = summe + modul.get_ects()
        return summe

    def ects_soll(self) -> int:
        """
        Rechnet aus, wie viele ECTS heute erreicht sein sollten.

        Ich verteile die Gesamt-ECTS gleichmaessig ueber die geplante
        Studienzeit und schaue, wie viel davon schon vorbei ist.
        """
        semester_liste = self.__studiengang.get_semester()
        if len(semester_liste) == 0:
            return 0

        # Das erste Semester in der Liste ist der Studienbeginn.
        start = semester_liste[0].get_start_datum()

        vergangene_tage = (date.today() - start).days
        if vergangene_tage < 0:
            vergangene_tage = 0

        geplante_tage = self.__studiengang.get_dauer_jahre() * 365
        gesamt_ects = self.__studiengang.get_gesamt_ects()

        soll = gesamt_ects * vergangene_tage / geplante_tage

        if soll > gesamt_ects:
            soll = gesamt_ects

        return round(soll)

    def ects_differenz(self) -> int:
        """
        Vergleicht Ist und Soll.

        Minus bedeutet Rueckstand, Plus bedeutet Vorsprung.
        """
        return self.ects_ist() - self.ects_soll()

    def module_bestanden(self) -> int:
        """Zaehlt, wie viele Module schon bestanden sind."""
        anzahl = 0
        for modul in self.__studiengang.alle_module():
            if modul.get_status() == ModulStatus.BESTANDEN:
                anzahl = anzahl + 1
        return anzahl

    def module_gesamt(self) -> int:
        """Gibt die Gesamtzahl der Module im Studiengang zurueck."""
        return self.__studiengang.get_anzahl_module()

    # ------------------------------------------------------------
    # Ziel 3: Lernstunden
    # ------------------------------------------------------------

    def stunden_woche(self) -> float:
        """Sucht die Lernstunden der laufenden Kalenderwoche."""
        heute = date.today().isocalendar()

        for lerneinheit in self.__studiengang.get_lerneinheiten():
            if lerneinheit.get_kalender_woche() == heute.week:
                if lerneinheit.get_jahr() == heute.year:
                    return lerneinheit.get_stunden()

        return 0.0

    def stunden_anteil(self) -> float:
        """
        Rechnet aus, wie viel vom Wochenziel schon geschafft ist.

        Das Ergebnis liegt zwischen 0 und 1 und wird fuer das
        Kreisdiagramm gebraucht.
        """
        ziel = self.__studiengang.get_ziel_stunden_woche()
        if ziel <= 0:
            return 0.0

        anteil = self.stunden_woche() / ziel
        if anteil > 1.0:
            anteil = 1.0

        return anteil
