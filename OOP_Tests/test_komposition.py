class Modul:
    def __init__(self, name, ects):
        self.__name = name
        self.__ects = ects

    def get_name(self):
        return self.__name

    def get_ects(self):
        return self.__ects


class Semester:
    def __init__(self, nummer):
        self.__nummer = nummer
        self.__module = []

    def modul_hinzufuegen(self, name, ects):
        neues_modul = Modul(name, ects)
        self.__module.append(neues_modul)

    def get_nummer(self):
        return self.__nummer

    def get_module(self):
        return self.__module

    def gesamt_ects(self):
        summe = 0
        for modul in self.__module:
            summe = summe + modul.get_ects()
        return summe


# Test: Semester erzeugen und Module hinzufuegen
semester = Semester(1)
semester.modul_hinzufuegen("Artificial Intelligence", 5)
semester.modul_hinzufuegen("Mathematik: Analysis", 5)

print("Semester:", semester.get_nummer())
print("Anzahl Module:", len(semester.get_module()))
print("Gesamt ECTS:", semester.gesamt_ects())

for modul in semester.get_module():
    print("-", modul.get_name(), "(", modul.get_ects(), "ECTS )")