import json

# Testdaten erstellen
daten = {
    "studiengang": "Angewandte Kuenstliche Intelligenz",
    "semester": 1,
    "module": [
        {"name": "Artificial Intelligence", "ects": 5, "note": 1.3},
        {"name": "Einfuehrung in die Programmierung mit Python", "ects": 5, "note": 2.0}
    ]
}

# Daten in JSON-Datei speichern
with open("testdaten.json", "w") as datei:
    json.dump(daten, datei, indent=4)

print("Daten gespeichert!")

# Daten wieder einlesen
with open("testdaten.json", "r") as datei:
    geladene_daten = json.load(datei)

print("Daten geladen:", geladene_daten["studiengang"])
print("Semester:", geladene_daten["semester"])