from enum import Enum


class ModulStatus(Enum):
    BESTANDEN = "Bestanden"
    LAUFEND = "Laufend"
    AUSSTEHEND = "Ausstehend"


class Modul:
    def __init__(self, name, ects, status):
        self.__name = name
        self.__ects = ects
        self.__status = status

    def get_name(self):
        return self.__name

    def get_status(self):
        return self.__status

    def ist_bestanden(self):
        return self.__status == ModulStatus.BESTANDEN


# Test: Module mit unterschiedlichem Status
modul1 = Modul("Artificial Intelligence", 5, ModulStatus.BESTANDEN)
modul2 = Modul("OOP mit Python", 5, ModulStatus.LAUFEND)

print(modul1.get_name(), "->", modul1.get_status().value)
print(modul2.get_name(), "->", modul2.get_status().value)

print("Ist AI bestanden?", modul1.ist_bestanden())
print("Ist OOP bestanden?", modul2.ist_bestanden())

# Alle moeglichen Status ausgeben
print("Moegliche Status:")
for status in ModulStatus:
    print("-", status.value)