"""
Startdatei des Studiums-Dashboards.

Diese Datei wird ausgefuehrt, um das Programm zu starten. Sie enthaelt
bewusst keine Logik, sondern uebergibt die Arbeit an die Application.

Aufruf auf der Kommandozeile:
    python main.py
"""

from application import Application


def main() -> None:
    """Startet die Anwendung."""
    anwendung = Application()
    anwendung.start()


# Dieser Block sorgt dafuer, dass die Anwendung nur startet, wenn die
# Datei direkt ausgefuehrt wird, und nicht beim Importieren.
if __name__ == "__main__":
    main()
