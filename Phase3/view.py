"""
Die Oberflaeche des Dashboards.

Die View ist ausschliesslich fuer die Darstellung zustaendig. Sie holt
sich die anzuzeigenden Werte vom KennzahlenRechner und die Modulliste
vom Controller. Klickt der Benutzer eine Schaltflaeche an, oeffnet sie
den passenden Dialog und ueberlaesst die eigentliche Verarbeitung dem
Controller.

Die drei Kacheln bilden die drei Ziele ab:
Notendurchschnitt, Studienfortschritt und woechentliche Lernstunden.
"""

import tkinter as tk
from tkinter import ttk

from controller import DashboardController
from dialoge import ModulDialog, NoteDialog, StundenDialog
from kennzahlen import KennzahlenRechner
from modelle import ModulStatus

# Mein Name steht nur im Fenstertitel. Er gehoert nicht zu den Daten,
# mit denen das Dashboard rechnet, deshalb ist er kein Attribut im
# Studiengang, sondern eine Konstante an dieser Stelle.
STUDENT_NAME = "Simon Schneider"

# Farben der Oberflaeche
FARBE_HINTERGRUND = "#EFEEE9"
FARBE_KACHEL = "#FFFFFF"
FARBE_RAHMEN = "#D8D6CF"
FARBE_TEXT = "#2C2C2A"
FARBE_TEXT_HELL = "#6B6B68"

# Farben der Notenampel
FARBE_GRUEN = "#1D9E75"
FARBE_GELB = "#BA7517"
FARBE_ROT = "#A32D2D"
FARBE_BLAU = "#185FA5"


def ampelfarbe(ampel: str) -> str:
    """Sucht die Farbe, die zum Ampelzustand gehoert."""
    if ampel == "gruen":
        return FARBE_GRUEN
    if ampel == "gelb":
        return FARBE_GELB
    return FARBE_ROT


class DashboardView:
    """Das Hauptfenster des Studiums-Dashboards."""

    def __init__(
        self, controller: DashboardController, rechner: KennzahlenRechner
    ) -> None:
        self.__controller: DashboardController = controller
        self.__rechner: KennzahlenRechner = rechner

        self.__fenster = tk.Tk()
        self.__fenster.title("Mein Studiums-Dashboard – " + STUDENT_NAME)
        self.__fenster.geometry("980x740")
        self.__fenster.configure(bg=FARBE_HINTERGRUND)
        self.__fenster.minsize(900, 680)

        self.__kopfzeile_aufbauen()
        self.__kacheln_aufbauen()
        self.__tabellenbereich_aufbauen()

        self.aktualisiere()

    def starten(self) -> None:
        """Startet die Anwendung und haelt das Fenster offen."""
        # Beim Aufbau steht die Breite der Zeichenflaechen noch nicht
        # fest. Mit update_idletasks lasse ich Tkinter das Fenster
        # fertig einrichten und zeichne die Kacheln danach noch einmal.
        # Sonst bleibt der Fortschrittsbalken auf seiner Ersatzbreite.
        self.__fenster.update_idletasks()
        self.zeichne_kacheln()

        self.__fenster.mainloop()

    # ------------------------------------------------------------------
    # Aktualisierung
    # ------------------------------------------------------------------

    def aktualisiere(self) -> None:
        """Zeichnet alle veraenderlichen Teile der Oberflaeche neu."""
        self.zeichne_kacheln()
        self.zeichne_tabelle()

    def zeichne_kacheln(self) -> None:
        """Aktualisiert die drei Zielkacheln."""
        self.__zeichne_notenkachel()
        self.__zeichne_fortschrittskachel()
        self.__zeichne_stundenkachel()

    def zeichne_tabelle(self) -> None:
        """Fuellt die Modultabelle neu."""
        for eintrag in self.__tabelle.get_children():
            self.__tabelle.delete(eintrag)

        studiengang = self.__controller.get_studiengang()

        for semester in studiengang.get_semester():
            for modul in semester.get_module():
                pruefung = modul.get_pruefungsleistung()

                if pruefung.ist_bewertet():
                    note_text = str(pruefung.get_note()).replace(".", ",")
                else:
                    note_text = "–"

                self.__tabelle.insert(
                    "",
                    "end",
                    values=(
                        modul.get_name(),
                        semester.get_nummer(),
                        modul.get_ects(),
                        modul.get_status().value,
                        pruefung.get_art().value,
                        note_text,
                    ),
                    tags=(self.__zeilenmarkierung(modul),),
                )

    def __zeilenmarkierung(self, modul) -> str:
        """Bestimmt, wie eine Tabellenzeile eingefaerbt wird."""
        if modul.get_status() == ModulStatus.BESTANDEN:
            return "bestanden"
        if modul.get_status() == ModulStatus.LAUFEND:
            return "laufend"
        return "ausstehend"

    # ------------------------------------------------------------------
    # Aufbau der Kopfzeile
    # ------------------------------------------------------------------

    def __kopfzeile_aufbauen(self) -> None:
        kopf = self.__kachel(self.__fenster)
        kopf.pack(fill="x", padx=16, pady=(16, 8))

        studiengang = self.__controller.get_studiengang()

        tk.Label(
            kopf,
            text="Mein Studiums-Dashboard",
            bg=FARBE_KACHEL,
            fg=FARBE_TEXT,
            font=("Segoe UI", 16),
        ).pack(side="left", padx=16, pady=12)

        tk.Label(
            kopf,
            text=studiengang.get_name(),
            bg=FARBE_KACHEL,
            fg=FARBE_TEXT_HELL,
            font=("Segoe UI", 10),
        ).pack(side="right", padx=16)

    # ------------------------------------------------------------------
    # Aufbau der drei Kacheln
    # ------------------------------------------------------------------

    def __kacheln_aufbauen(self) -> None:
        bereich = tk.Frame(self.__fenster, bg=FARBE_HINTERGRUND)
        bereich.pack(fill="x", padx=16)

        # Alle drei Spalten sollen gleich breit sein. Das weight allein
        # reicht dafuer nicht, weil Tkinter jeder Spalte zuerst so viel
        # Platz gibt, wie ihr Inhalt braucht. Spalten mit demselben
        # uniform-Kuerzel bekommen dagegen immer dieselbe Breite.
        bereich.columnconfigure(0, weight=1, uniform="kacheln")
        bereich.columnconfigure(1, weight=1, uniform="kacheln")
        bereich.columnconfigure(2, weight=1, uniform="kacheln")

        self.__notenkachel_aufbauen(bereich)
        self.__fortschrittskachel_aufbauen(bereich)
        self.__stundenkachel_aufbauen(bereich)

    def __notenkachel_aufbauen(self, eltern: tk.Widget) -> None:
        kachel = self.__kachel(eltern)
        kachel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        self.__ueberschrift(kachel, "NOTENDURCHSCHNITT")

        self.__noten_wert = tk.Label(
            kachel,
            text="–",
            bg=FARBE_KACHEL,
            fg=FARBE_GRUEN,
            font=("Segoe UI", 34),
        )
        self.__noten_wert.pack(anchor="w", padx=16)

        self.__noten_ziel = tk.Label(
            kachel,
            text="",
            bg=FARBE_KACHEL,
            fg=FARBE_TEXT_HELL,
            font=("Segoe UI", 9),
        )
        self.__noten_ziel.pack(anchor="w", padx=16, pady=(0, 10))

        self.__legende(kachel, FARBE_GRUEN, "1,0 – 1,9 auf Kurs")
        self.__legende(kachel, FARBE_GELB, "über Ziel, noch erreichbar")
        self.__legende(kachel, FARBE_ROT, "Ziel nicht mehr erreichbar")

        self.__noten_hinweis = tk.Label(
            kachel,
            text="",
            bg=FARBE_KACHEL,
            fg=FARBE_TEXT_HELL,
            font=("Segoe UI", 8),
        )
        self.__noten_hinweis.pack(anchor="w", padx=16, pady=(8, 14))

    def __fortschrittskachel_aufbauen(self, eltern: tk.Widget) -> None:
        kachel = self.__kachel(eltern)
        kachel.grid(row=0, column=1, sticky="nsew", padx=8)

        self.__ueberschrift(kachel, "STUDIENFORTSCHRITT")

        self.__ects_wert = tk.Label(
            kachel,
            text="–",
            bg=FARBE_KACHEL,
            fg=FARBE_TEXT,
            font=("Segoe UI", 24),
        )
        self.__ects_wert.pack(anchor="w", padx=16)

        tk.Label(
            kachel,
            text="Ziel: Abschluss in der geplanten Studienzeit",
            bg=FARBE_KACHEL,
            fg=FARBE_TEXT_HELL,
            font=("Segoe UI", 9),
        ).pack(anchor="w", padx=16, pady=(0, 12))

        # Der Fortschrittsbalken wird gezeichnet, damit neben dem
        # Ist-Stand auch die Soll-Marke dargestellt werden kann.
        self.__balken = tk.Canvas(
            kachel,
            height=34,
            bg=FARBE_KACHEL,
            highlightthickness=0,
        )
        self.__balken.pack(fill="x", padx=16)

        self.__module_text = tk.Label(
            kachel,
            text="",
            bg=FARBE_KACHEL,
            fg=FARBE_TEXT_HELL,
            font=("Segoe UI", 9),
        )
        self.__module_text.pack(anchor="w", padx=16, pady=(8, 6))

        self.__differenz_text = tk.Label(
            kachel,
            text="",
            bg=FARBE_KACHEL,
            font=("Segoe UI", 9),
        )
        self.__differenz_text.pack(anchor="w", padx=16, pady=(0, 14))

    def __stundenkachel_aufbauen(self, eltern: tk.Widget) -> None:
        kachel = self.__kachel(eltern)
        kachel.grid(row=0, column=2, sticky="nsew", padx=(8, 0))

        self.__ueberschrift(kachel, "LERNSTUNDEN DIESE WOCHE")

        self.__stunden_wert = tk.Label(
            kachel,
            text="–",
            bg=FARBE_KACHEL,
            fg=FARBE_BLAU,
            font=("Segoe UI", 34),
        )
        self.__stunden_wert.pack(anchor="w", padx=16)

        self.__stunden_ziel = tk.Label(
            kachel,
            text="",
            bg=FARBE_KACHEL,
            fg=FARBE_TEXT_HELL,
            font=("Segoe UI", 9),
        )
        self.__stunden_ziel.pack(anchor="w", padx=16, pady=(0, 6))

        self.__ring = tk.Canvas(
            kachel,
            width=150,
            height=150,
            bg=FARBE_KACHEL,
            highlightthickness=0,
        )
        self.__ring.pack(pady=(0, 12))

    # ------------------------------------------------------------------
    # Zeichnen der Kachelinhalte
    # ------------------------------------------------------------------

    def __zeichne_notenkachel(self) -> None:
        studiengang = self.__controller.get_studiengang()
        durchschnitt = self.__rechner.notendurchschnitt()
        farbe = ampelfarbe(self.__rechner.noten_ampel())

        if durchschnitt is None:
            self.__noten_wert.config(text="–", fg=FARBE_TEXT_HELL)
            self.__noten_hinweis.config(text="Noch keine Note eingetragen.")
        else:
            text = str(durchschnitt).replace(".", ",")
            self.__noten_wert.config(text=text, fg=farbe)

            bester = str(self.__rechner.bester_moeglicher_schnitt())
            self.__noten_hinweis.config(
                text="Bestenfalls erreichbar: " + bester.replace(".", ",")
            )

        ziel = str(studiengang.get_ziel_note()).replace(".", ",")
        self.__noten_ziel.config(text="Ziel: " + ziel + " oder besser")

    def __zeichne_fortschrittskachel(self) -> None:
        studiengang = self.__controller.get_studiengang()
        ist = self.__rechner.ects_ist()
        soll = self.__rechner.ects_soll()
        gesamt = studiengang.get_gesamt_ects()
        differenz = self.__rechner.ects_differenz()

        self.__ects_wert.config(text=str(ist) + " / " + str(gesamt) + " ECTS")

        bestanden = self.__rechner.module_bestanden()
        alle = self.__rechner.module_gesamt()
        self.__module_text.config(
            text=str(bestanden) + " von " + str(alle) + " Modulen bestanden"
        )

        if differenz < 0:
            self.__differenz_text.config(
                text=str(-differenz) + " ECTS im Rückstand", fg=FARBE_ROT
            )
        elif differenz > 0:
            self.__differenz_text.config(
                text=str(differenz) + " ECTS im Vorsprung", fg=FARBE_GRUEN
            )
        else:
            self.__differenz_text.config(text="genau im Plan", fg=FARBE_GRUEN)

        self.__zeichne_balken(ist, soll, gesamt)

    def __zeichne_balken(self, ist: int, soll: int, gesamt: int) -> None:
        """Zeichnet den Fortschrittsbalken mit Ist-Stand und Soll-Marke."""
        self.__balken.delete("all")

        # Die tatsaechliche Breite steht erst fest, wenn das Fenster
        # aufgebaut ist. Vorher wird ein Ersatzwert verwendet.
        breite = self.__balken.winfo_width()
        if breite <= 1:
            breite = 260

        hoehe = 12
        oben = 4

        # Hintergrund
        self.__balken.create_rectangle(
            0, oben, breite, oben + hoehe, fill=FARBE_RAHMEN, width=0
        )

        # Ist-Stand
        if gesamt > 0:
            ist_breite = breite * ist / gesamt
            if ist_breite > 0:
                self.__balken.create_rectangle(
                    0, oben, ist_breite, oben + hoehe, fill=FARBE_GRUEN, width=0
                )

            # Soll-Marke
            soll_x = breite * soll / gesamt
            self.__balken.create_rectangle(
                soll_x - 1,
                oben - 3,
                soll_x + 1,
                oben + hoehe + 3,
                fill=FARBE_GELB,
                width=0,
            )
            self.__balken.create_text(
                min(soll_x, breite - 40),
                oben + hoehe + 12,
                text="Soll: " + str(soll),
                fill=FARBE_GELB,
                font=("Segoe UI", 8),
                anchor="center",
            )

    def __zeichne_stundenkachel(self) -> None:
        studiengang = self.__controller.get_studiengang()
        stunden = self.__rechner.stunden_woche()
        ziel = studiengang.get_ziel_stunden_woche()
        anteil = self.__rechner.stunden_anteil()

        self.__stunden_wert.config(
            text=str(stunden).replace(".", ",") + " h"
        )
        self.__stunden_ziel.config(
            text="Ziel: mindestens "
            + str(ziel).replace(".", ",")
            + " Stunden pro Woche"
        )

        self.__zeichne_ring(stunden, ziel, anteil)

    def __zeichne_ring(self, stunden: float, ziel: float, anteil: float) -> None:
        """Zeichnet das Kreisdiagramm der Lernstunden."""
        self.__ring.delete("all")

        links, oben, rechts, unten = 20, 15, 130, 125

        # Grauer Grundkreis
        self.__ring.create_oval(
            links, oben, rechts, unten, outline=FARBE_RAHMEN, width=14
        )

        # Blauer Anteil, im Uhrzeigersinn ab oben
        if anteil > 0:
            self.__ring.create_arc(
                links,
                oben,
                rechts,
                unten,
                start=90,
                extent=-359.9 * anteil,
                style="arc",
                outline=FARBE_BLAU,
                width=14,
            )

        mitte_x = (links + rechts) / 2
        mitte_y = (oben + unten) / 2

        self.__ring.create_text(
            mitte_x,
            mitte_y - 8,
            text=str(stunden).replace(".", ",")
            + " / "
            + str(ziel).replace(".", ",")
            + " h",
            fill=FARBE_TEXT,
            font=("Segoe UI", 12),
        )
        self.__ring.create_text(
            mitte_x,
            mitte_y + 12,
            text=str(round(anteil * 100)) + " % erreicht",
            fill=FARBE_TEXT_HELL,
            font=("Segoe UI", 8),
        )

    # ------------------------------------------------------------------
    # Aufbau von Aktionsleiste und Tabelle
    # ------------------------------------------------------------------

    def __tabellenbereich_aufbauen(self) -> None:
        kachel = self.__kachel(self.__fenster)
        kachel.pack(fill="both", expand=True, padx=16, pady=(8, 16))

        self.__ueberschrift(kachel, "AKTUELLE MODULE")

        leiste = tk.Frame(kachel, bg=FARBE_KACHEL)
        leiste.pack(fill="x", padx=16, pady=(0, 10))

        tk.Button(
            leiste,
            text="Modul hinzufügen",
            width=22,
            command=self.modul_hinzufuegen,
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            leiste,
            text="Prüfungsergebnis eintragen",
            width=26,
            command=self.note_eintragen,
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            leiste,
            text="Lernstunden eintragen",
            width=22,
            command=self.stunden_eintragen,
        ).pack(side="left")

        self.__tabelle_aufbauen(kachel)

    def __tabelle_aufbauen(self, eltern: tk.Widget) -> None:
        rahmen = tk.Frame(eltern, bg=FARBE_KACHEL)
        rahmen.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        spalten = ("modul", "semester", "ects", "status", "art", "note")

        self.__tabelle = ttk.Treeview(
            rahmen, columns=spalten, show="headings", height=12
        )

        self.__tabelle.heading("modul", text="Modul")
        self.__tabelle.heading("semester", text="Semester")
        self.__tabelle.heading("ects", text="ECTS")
        self.__tabelle.heading("status", text="Status")
        self.__tabelle.heading("art", text="Prüfungsform")
        self.__tabelle.heading("note", text="Note")

        # Die Modulnamen sind lang, deshalb bekommt die erste Spalte
        # den meisten Platz. Bei den uebrigen Spalten steht
        # stretch=False, damit sie ihre Breite behalten und der
        # restliche Platz komplett an die Modulspalte geht.
        self.__tabelle.column("modul", width=360, anchor="w")
        self.__tabelle.column("semester", width=75, anchor="center", stretch=False)
        self.__tabelle.column("ects", width=55, anchor="center", stretch=False)
        self.__tabelle.column("status", width=100, anchor="center", stretch=False)
        self.__tabelle.column("art", width=130, anchor="center", stretch=False)
        self.__tabelle.column("note", width=60, anchor="center", stretch=False)

        # Farbige Markierung je nach Bearbeitungszustand
        self.__tabelle.tag_configure("bestanden", foreground=FARBE_GRUEN)
        self.__tabelle.tag_configure("laufend", foreground=FARBE_BLAU)
        self.__tabelle.tag_configure("ausstehend", foreground=FARBE_TEXT_HELL)

        leiste = ttk.Scrollbar(
            rahmen, orient="vertical", command=self.__tabelle.yview
        )
        self.__tabelle.configure(yscrollcommand=leiste.set)

        self.__tabelle.pack(side="left", fill="both", expand=True)
        leiste.pack(side="right", fill="y")

    # ------------------------------------------------------------------
    # Reaktion auf die Schaltflaechen
    # ------------------------------------------------------------------

    def modul_hinzufuegen(self) -> None:
        """Oeffnet den Dialog zum Anlegen eines Moduls."""
        ModulDialog(self.__fenster, self.__controller)

    def note_eintragen(self) -> None:
        """Oeffnet den Dialog zum Eintragen eines Pruefungsergebnisses."""
        NoteDialog(self.__fenster, self.__controller)

    def stunden_eintragen(self) -> None:
        """Oeffnet den Dialog zum Erfassen der Lernstunden."""
        StundenDialog(self.__fenster, self.__controller)

    # ------------------------------------------------------------------
    # Kleine Bausteine, die mehrfach gebraucht werden
    # ------------------------------------------------------------------

    def __kachel(self, eltern: tk.Widget) -> tk.Frame:
        """Erzeugt eine weisse Flaeche mit dünnem Rahmen."""
        return tk.Frame(
            eltern,
            bg=FARBE_KACHEL,
            highlightbackground=FARBE_RAHMEN,
            highlightthickness=1,
        )

    def __ueberschrift(self, eltern: tk.Widget, text: str) -> None:
        tk.Label(
            eltern,
            text=text,
            bg=FARBE_KACHEL,
            fg=FARBE_TEXT_HELL,
            font=("Segoe UI", 8),
        ).pack(anchor="w", padx=16, pady=(14, 4))

    def __legende(self, eltern: tk.Widget, farbe: str, text: str) -> None:
        """Zeigt einen farbigen Punkt mit Beschriftung."""
        zeile = tk.Frame(eltern, bg=FARBE_KACHEL)
        zeile.pack(anchor="w", padx=16, pady=1)

        punkt = tk.Canvas(
            zeile, width=12, height=12, bg=FARBE_KACHEL, highlightthickness=0
        )
        punkt.create_oval(2, 2, 11, 11, fill=farbe, outline="")
        punkt.pack(side="left", padx=(0, 6))

        tk.Label(
            zeile,
            text=text,
            bg=FARBE_KACHEL,
            fg=FARBE_TEXT_HELL,
            font=("Segoe UI", 8),
        ).pack(side="left")
