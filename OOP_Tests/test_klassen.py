class Modul:
    def __init__(self, name, ects):
        self.__name = name
        self.__ects = ects

    def get_name(self):
        return self.__name

    def get_ects(self):
        return self.__ects


# Test: Ein Modul-Objekt erzeugen
modul = Modul("OOP mit Python", 5)

print("Name:", modul.get_name())
print("ECTS:", modul.get_ects())