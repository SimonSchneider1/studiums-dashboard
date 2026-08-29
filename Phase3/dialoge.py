"""
Die drei Eingabefenster des Dashboards.

Jedes Fenster hat ein paar Eingabefelder und die beiden Schaltflaechen
"Abbrechen" und "Speichern". Beim Speichern werden die Eingaben
geprueft und an den Controller weitergegeben. Ist etwas falsch,
erscheint eine Meldung und das Fenster bleibt offen.
"""

import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from modelle import PruefungsArt

WEISS = "#FFFFFF"
GRAU = "#6B6B68"


# ----------------------------------------------------------------
# Hilfsfunktionen zum Umwandeln der Eingaben
# ----------------------------------------------------------------


def ganzzahl(text: str, feldname: str) -> int:
    """Macht aus einer Eingabe eine ganze Zahl."""
    text = text.strip()
    if text == "":
        raise ValueError("Bitte einen Wert fuer " + feldname + " eingeben.")
    try:
        return int(text)
    except ValueError:
        raise ValueError(feldname + " muss eine ganze Zahl sein.")


def kommazahl(text: str, feldname: str) -> float:
    """
    Macht aus einer Eingabe eine Kommazahl.

    Komma und Punkt sind beide erlaubt, weil man im Deutschen
    normalerweise ein Komma schreibt.
    """
    text = text.strip().replace(",", ".")
    if text == "":
        raise ValueError("Bitte einen Wert fuer " + feldname + " eingeben.")
    try:
        return float(text)
    except ValueError:
        raise ValueError(feldname + " muss eine Zahl sein.")


def datum_lesen(text: str) -> date:
    """Macht aus einer Eingabe im Format JJJJ-MM-TT ein Datum."""
    try:
        return date.fromisoformat(text.strip())
    except ValueError:
        raise ValueError("Das Datum muss so aussehen: JJJJ-MM-TT")


def art_suchen(text: str) -> PruefungsArt:
    """Sucht die Pruefungsart, die zum ausgewaehlten Text gehoert."""
    for art in PruefungsArt:
        if art.value == text:
            return art
    raise ValueError("Bitte eine Pruefungsform auswaehlen.")


def beschriftung(fenster: tk.Widget, text: str, zeile: int) -> None:
    """Setzt eine kleine Beschriftung ueber ein Eingabefeld."""
    label = tk.Label(
        fenster,
        text=text,
        bg=WEISS,
        fg=GRAU,
        font=("Segoe UI", 9),
    )
    label.grid(row=zeile, column=0, sticky="w", pady=(6, 2))


def hinweis(fenster: tk.Widget, text: str, zeile: int) -> None:
    """Setzt einen kleinen Hinweistext unter die Felder."""
    label = tk.Label(
        fenster,
        text=text,
        bg=WEISS,
        fg=GRAU,
        font=("Segoe UI", 8),
    )
    label.grid(row=zeile, column=0, sticky="w", pady=(8, 0))


# ----------------------------------------------------------------
# Dialog 1: Modul hinzufuegen
# ----------------------------------------------------------------


class ModulDialog:
    """Fenster zum Anlegen eines neuen Moduls."""

    def __init__(self, eltern: tk.Misc, controller) -> None:
        self.__controller = controller

        self.__fenster = tk.Toplevel(eltern)
        self.__fenster.title("Modul hinzufuegen")
        self.__fenster.configure(bg=WEISS, padx=24, pady=20)
        self.__fenster.resizable(False, False)

        beschriftung(self.__fenster, "Modulname", 0)
        self.__name = tk.Entry(self.__fenster, width=40)
        self.__name.grid(row=1, column=0, sticky="we")

        beschriftung(self.__fenster, "Semester", 2)
        self.__semester = tk.Entry(self.__fenster, width=40)
        self.__semester.insert(0, "1")
        self.__semester.grid(row=3, column=0, sticky="we")

        beschriftung(self.__fenster, "ECTS", 4)
        self.__ects = tk.Entry(self.__fenster, width=40)
        self.__ects.insert(0, "5")
        self.__ects.grid(row=5, column=0, sticky="we")

        beschriftung(self.__fenster, "Pruefungsform", 6)
        # Die Auswahlliste baue ich direkt aus dem Enum auf. So muss ich
        # die Pruefungsformen nicht an zwei Stellen pflegen.
        namen = []
        for art in PruefungsArt:
            namen.append(art.value)
        self.__art = ttk.Combobox(
            self.__fenster, width=37, state="readonly", values=namen
        )
        self.__art.current(0)
        self.__art.grid(row=7, column=0, sticky="we")

        hinweis(
            self.__fenster,
            "Ein Semester, das es noch nicht gibt, wird angelegt.",
            8,
        )

        leiste = tk.Frame(self.__fenster, bg=WEISS)
        leiste.grid(row=9, column=0, sticky="e", pady=(18, 0))

        abbrechen = tk.Button(
            leiste, text="Abbrechen", width=12, command=self.__fenster.destroy
        )
        abbrechen.pack(side="left", padx=(0, 8))

        speichern = tk.Button(
            leiste, text="Speichern", width=12, command=self.__speichern
        )
        speichern.pack(side="left")

        # Das Fenster nimmt alle Eingaben, bis es geschlossen wird.
        self.__fenster.grab_set()
        self.__fenster.wait_window()

    def __speichern(self) -> None:
        """Prueft die Eingaben und gibt sie an den Controller weiter."""
        try:
            semester_nummer = ganzzahl(self.__semester.get(), "Semester")
            ects = ganzzahl(self.__ects.get(), "ECTS")
            art = art_suchen(self.__art.get())

            self.__controller.modul_hinzufuegen(
                semester_nummer, self.__name.get(), ects, art
            )
        except ValueError as fehler:
            messagebox.showerror(
                "Eingabe pruefen", str(fehler), parent=self.__fenster
            )
            return

        self.__fenster.destroy()


# ----------------------------------------------------------------
# Dialog 2: Pruefungsergebnis eintragen
# ----------------------------------------------------------------


class NoteDialog:
    """Fenster zum Eintragen einer Note."""

    def __init__(self, eltern: tk.Misc, controller) -> None:
        self.__controller = controller

        self.__fenster = tk.Toplevel(eltern)
        self.__fenster.title("Pruefungsergebnis eintragen")
        self.__fenster.configure(bg=WEISS, padx=24, pady=20)
        self.__fenster.resizable(False, False)

        beschriftung(self.__fenster, "Modul", 0)
        namen = []
        for modul in controller.get_studiengang().alle_module():
            namen.append(modul.get_name())
        self.__modul = ttk.Combobox(
            self.__fenster, width=37, state="readonly", values=namen
        )
        if len(namen) > 0:
            self.__modul.current(0)
        self.__modul.grid(row=1, column=0, sticky="we")

        beschriftung(self.__fenster, "Note (1,0 bis 5,0)", 2)
        self.__note = tk.Entry(self.__fenster, width=40)
        self.__note.grid(row=3, column=0, sticky="we")

        beschriftung(self.__fenster, "Datum (JJJJ-MM-TT)", 4)
        self.__datum = tk.Entry(self.__fenster, width=40)
        self.__datum.insert(0, date.today().isoformat())
        self.__datum.grid(row=5, column=0, sticky="we")

        hinweis(
            self.__fenster,
            "Bis 4,0 gilt das Modul als bestanden.",
            6,
        )

        leiste = tk.Frame(self.__fenster, bg=WEISS)
        leiste.grid(row=7, column=0, sticky="e", pady=(18, 0))

        abbrechen = tk.Button(
            leiste, text="Abbrechen", width=12, command=self.__fenster.destroy
        )
        abbrechen.pack(side="left", padx=(0, 8))

        speichern = tk.Button(
            leiste, text="Speichern", width=12, command=self.__speichern
        )
        speichern.pack(side="left")

        self.__fenster.grab_set()
        self.__fenster.wait_window()

    def __speichern(self) -> None:
        """Prueft die Eingaben und gibt sie an den Controller weiter."""
        try:
            modul_name = self.__modul.get()
            if modul_name == "":
                raise ValueError("Bitte ein Modul auswaehlen.")

            note = kommazahl(self.__note.get(), "Note")
            pruefungsdatum = datum_lesen(self.__datum.get())

            self.__controller.note_eintragen(modul_name, note, pruefungsdatum)
        except ValueError as fehler:
            messagebox.showerror(
                "Eingabe pruefen", str(fehler), parent=self.__fenster
            )
            return

        self.__fenster.destroy()


# ----------------------------------------------------------------
# Dialog 3: Lernstunden eintragen
# ----------------------------------------------------------------


class StundenDialog:
    """Fenster zum Eintragen der Lernstunden einer Woche."""

    def __init__(self, eltern: tk.Misc, controller) -> None:
        self.__controller = controller

        self.__fenster = tk.Toplevel(eltern)
        self.__fenster.title("Lernstunden eintragen")
        self.__fenster.configure(bg=WEISS, padx=24, pady=20)
        self.__fenster.resizable(False, False)

        # Als Vorschlag trage ich die aktuelle Woche ein.
        heute = date.today().isocalendar()

        beschriftung(self.__fenster, "Kalenderwoche", 0)
        self.__woche = tk.Entry(self.__fenster, width=40)
        self.__woche.insert(0, str(heute.week))
        self.__woche.grid(row=1, column=0, sticky="we")

        beschriftung(self.__fenster, "Jahr", 2)
        self.__jahr = tk.Entry(self.__fenster, width=40)
        self.__jahr.insert(0, str(heute.year))
        self.__jahr.grid(row=3, column=0, sticky="we")

        beschriftung(self.__fenster, "Stunden", 4)
        self.__stunden = tk.Entry(self.__fenster, width=40)
        self.__stunden.grid(row=5, column=0, sticky="we")

        hinweis(
            self.__fenster,
            "Ein vorhandener Eintrag fuer diese Woche wird ersetzt.",
            6,
        )

        leiste = tk.Frame(self.__fenster, bg=WEISS)
        leiste.grid(row=7, column=0, sticky="e", pady=(18, 0))

        abbrechen = tk.Button(
            leiste, text="Abbrechen", width=12, command=self.__fenster.destroy
        )
        abbrechen.pack(side="left", padx=(0, 8))

        speichern = tk.Button(
            leiste, text="Speichern", width=12, command=self.__speichern
        )
        speichern.pack(side="left")

        self.__fenster.grab_set()
        self.__fenster.wait_window()

    def __speichern(self) -> None:
        """Prueft die Eingaben und gibt sie an den Controller weiter."""
        try:
            woche = ganzzahl(self.__woche.get(), "Kalenderwoche")
            jahr = ganzzahl(self.__jahr.get(), "Jahr")
            stunden = kommazahl(self.__stunden.get(), "Stunden")

            self.__controller.stunden_eintragen(woche, jahr, stunden)
        except ValueError as fehler:
            messagebox.showerror(
                "Eingabe pruefen", str(fehler), parent=self.__fenster
            )
            return

        self.__fenster.destroy()
