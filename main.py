import csv
from datetime import date, timedelta
from pathlib import Path

KATALOG = Path(__file__).resolve().parent
POLA_SPRZEDAZY = ["data", "produkt", "typ", "ilosc", "cena_grosze"]
POLA_STANU = ["nazwa", "cena_grosze", "ilosc", "typ", "szczegoly"]


class Produkt:
    typ = "zwykly"

    def __init__(self, nazwa, cena_grosze, ilosc):
        self.nazwa = nazwa.strip()
        if not self.nazwa:
            raise ValueError("Podaj nazwę produktu.")
        if type(cena_grosze) is not int or cena_grosze <= 0:
            raise ValueError("Podaj dodanią cenę w pełnych groszach.")
        if type(ilosc) is not int or ilosc < 0:
            raise ValueError("Stan musi być liczbą całkowitą od zera wzwyż.")
        self.cena_grosze = cena_grosze
        self.ilosc = ilosc

    def dostawa(self, ilosc):
        if type(ilosc) is not int or ilosc <= 0:
            raise ValueError("Podaj dodatnią liczbę całkowitą.")
        self.ilosc += ilosc

    def cena_dla(self, vip=False):
        if vip:
            return cena_z_rabatem(self.cena_grosze)
        return self.cena_grosze

    def sprzedaj(self, ilosc, vip=False):
        if type(ilosc) is not int or ilosc <= 0:
            raise ValueError("Podaj dodatnią liczbę całkowitą.")
        if ilosc > self.ilosc:
            raise ValueError("Za mało towaru.")
        self.ilosc -= ilosc
        return ilosc * self.cena_dla(vip)

    def opis(self):
        cena = self.cena_grosze / 100  # 1500 15.0
        return f"{self.nazwa} | {cena:.2f} zł | {self.ilosc} szt."

    def szczegoly(self):
        return ""


class ProduktSpozywczy(Produkt):
    typ = "spozywczy"

    def __init__(self, nazwa, cena_grosze, ilosc, data_waznosci):
        super().__init__(nazwa, cena_grosze, ilosc)
        self.data_waznosci = data_waznosci

    def sprzedaj(self, ilosc, vip=False):
        if self.data_waznosci < date.today():
            raise ValueError("Minął termin ważności.")
        return super().sprzedaj(ilosc, vip)

    def opis(self):
        return f"{super().opis()} | termin do {self.data_waznosci}"

    def szczegoly(self):
        return self.data_waznosci.isoformat()


class ProduktElektroniczny(Produkt):
    typ = "elektroniczny"

    def __init__(self, nazwa, cena_grosze, ilosc, gwarancja):
        super().__init__(nazwa, cena_grosze, ilosc)
        if type(gwarancja) is not int or gwarancja < 0:
            raise ValueError("Sprawdź liczbę miesięcy.")
        self.gwarancja = gwarancja

    def opis(self):
        return f"{super().opis()} | gwarancja {self.gwarancja} mies."

    def szczegoly(self):
        return str(self.gwarancja)  # 24 "24"


class Magazyn:
    def __init__(self, katalog=KATALOG):
        self.produkty = {}
        self.sciezka_stanu = katalog / "stan.csv"  # zjazd_3/stan.csv
        self.sciezka_sprzedazy = katalog / "sprzedaz.csv"  # zjazd_3/sprzedaz.csv
        self.wczytaj()
        if not self.sciezka_sprzedazy.exists() or self.sciezka_sprzedazy.stat().st_size == 0:
            with self.sciezka_sprzedazy.open("w", encoding="utf-8", newline="") as plik:  # \n
                csv.writer(plik).writerow(POLA_SPRZEDAZY)

    def dodaj(self, produkt):
        numer = len(self.produkty) + 1
        self.produkty[numer] = produkt
        return numer

    def znajdz(self, numer):
        if numer not in self.produkty:
            raise ValueError("Nie ma takiego produktu.")
        return self.produkty[numer]

    def pokaz(self, fragment=""):
        wiersze = []
        for numer, produkt in self.produkty.items():
            if fragment.lower() in produkt.nazwa.lower():  # MYSZ mysz
                cena = f"{produkt.cena_grosze / 100:.2f}"  # 15.00
                szczegoly = produkt.szczegoly() or "-"
                wiersz = [str(numer), produkt.nazwa, produkt.typ, cena, str(produkt.ilosc), szczegoly]
                wiersze.append(wiersz)
        if wiersze:
            wyswietl_tabele(wiersze)
        else:
            print("Brak pasujących produktów")

    def wartosc(self):
        suma = 0
        for produkt in self.produkty.values():
            suma += produkt.cena_grosze * produkt.ilosc
        return suma

    def sprzedaj(self, numer, ilosc, vip=False):
        produkt = self.znajdz(numer)
        kwota = produkt.sprzedaj(ilosc, vip)
        cena = kwota // ilosc  # 7 // 2 = 3      7 / 2 = 3.5
        self.zapisz_sprzedaz(produkt, ilosc, cena)
        self.zapisz()
        return kwota

    def zapisz_sprzedaz(self, produkt, ilosc, cena):
        dzis = date.today().isoformat()
        with self.sciezka_sprzedazy.open("a", encoding="utf-8", newline="") as plik:
            wiersz = [dzis, produkt.nazwa, produkt.typ, ilosc, cena]
            csv.writer(plik).writerow(wiersz)

    def wczytaj(self):
        if not self.sciezka_stanu.exists():
            self.dodaj(Produkt("Kubek", 1500, 20))
            termin = date.today() + timedelta(days=30)
            self.dodaj(ProduktSpozywczy("Kawa", 2500, 30, termin))
            self.dodaj(ProduktElektroniczny("Mysz", 4900, 15, 24))
            self.zapisz()
            return
        with self.sciezka_stanu.open("r", encoding="utf-8", newline="") as plik:
            czytnik = csv.DictReader(plik)
            if czytnik.fieldnames != POLA_STANU:
                raise ValueError("Sprawdź nagłówek stan.csv.")
            for wiersz in czytnik:
                nazwa = wiersz["nazwa"]
                cena = int(wiersz["cena_grosze"])
                ilosc = int(wiersz["ilosc"])
                produkt = utworz_produkt(wiersz["typ"], nazwa, cena, ilosc, wiersz["szczegoly"])
                self.dodaj(produkt)

    def zapisz(self):
        tymczasowy = self.sciezka_stanu.with_suffix(".tmp")
        with tymczasowy.open("w", encoding="utf-8", newline="") as plik:
            zapis = csv.writer(plik)
            zapis.writerow(POLA_STANU)
            for produkt in self.produkty.values():
                szczegoly = produkt.szczegoly()
                zapis.writerow([produkt.nazwa, produkt.cena_grosze, produkt.ilosc, produkt.typ, szczegoly])
        tymczasowy.replace(self.sciezka_stanu)


def wyswietl_wiersz(pola, szerokosci):
    linia = "|"
    for indeks, tekst in enumerate(pola):
        komorka = tekst.ljust(szerokosci[indeks])
        linia += " " + komorka + " |"
    print(linia)


def wyswietl_tabele(wiersze):
    naglowki = ["ID", "Nazwa", "Typ", "Cena zł", "Stan", "Ważność/gwarancja mies."]
    szerokosci = []
    for naglowek in naglowki:
        szerokosci.append(len(naglowek) + 2)
    for wiersz in wiersze:
        for indeks, tekst in enumerate(wiersz):
            szerokosci[indeks] = max(szerokosci[indeks], len(tekst))
    ramka = "+"
    for szerokosc in szerokosci:
        ramka += "-" * (szerokosc + 2) + "+"
    print(ramka)
    wyswietl_wiersz(naglowki, szerokosci)
    print(ramka.replace("-", "="))
    for wiersz in wiersze:
        wyswietl_wiersz(wiersz, szerokosci)
        print(ramka)


def cena_z_rabatem(cena):
    po_rabacie = (cena * 90 + 50) // 100  # 139.5 13950 //100 = 139, 14000 // 100 = 140
    return max(1, po_rabacie)


def utworz_produkt(typ, nazwa, cena, ilosc, szczegoly):
    if typ == "zwykly":
        return Produkt(nazwa, cena, ilosc)
    if typ == "spozywczy":
        return ProduktSpozywczy(nazwa, cena, ilosc, date.fromisoformat(szczegoly))  # rrrr-mm-dd
    if typ == "elektroniczny":
        return ProduktElektroniczny(nazwa, cena, ilosc, int(szczegoly))
    raise ValueError("Nieznany typ produktu")


def wczytaj_produkt():
    typy = {"1": "zwykly", "2": "spozywczy", "3": "elektroniczny"}
    wybor = input("Typ (1 zwykły, 2 spożywczy, 3 elektronika): ").strip()
    if wybor not in typy:
        raise ValueError("Wybierz typ 1, 2 lub 3.")
    typ = typy[wybor]
    nazwa = input("Nazwa: ")
    cena = int(input("Cena jednej sztuki w groszach: "))
    ilosc = int(input("Stan początkowy: "))
    szczegoly = ""
    if typ == "spozywczy":
        szczegoly = input("Termin ważności (RRRR-MM-DD): ").strip()

    elif typ == "elektroniczny":
        szczegoly = input("Gwarancja w miesiącach: ").strip()

    return utworz_produkt(typ, nazwa, cena, ilosc, szczegoly)


def main():
    magazyn = Magazyn()
    while True:
        print("=== MAGAZYN ===")
        print("1. Produkty")
        print("2. Dodaj produkty")
        print("3. Sprzedaj")
        print("4. Dostawa")
        print("5. Wyszukaj")
        print("6. Wartość magazynu")
        print("0. Wyjście")
        wybor = input("Wybierz: ").strip()

        try:
            if wybor == "1":
                magazyn.pokaz()
            elif wybor == "2":
                numer = magazyn.dodaj(wczytaj_produkt())
                magazyn.zapisz()
                print(f"Dodano produkt nr {numer}.")
            elif wybor == "3":
                magazyn.pokaz()
                numer = int(input("Numer produktu: "))
                ilosc = int(input("Ile sztuk sprzedać? "))
                rodzaj = input("Cena (1 zwykła, 2 VIP z rabatem (10%): ").strip()
                if rodzaj not in ("1", "2"):
                    raise ValueError("Wybierz rodzaj ceny 1 lub 2.")
                vip = rodzaj == "2"  # = przypisanie, == porownanie
                kwota = magazyn.sprzedaj(numer, ilosc, vip)
                print(f"Do zapłaty: {kwota / 100:.2f} zł")
            elif wybor == "4":
                numer = int(input("Numer produktu: "))
                produkt = magazyn.znajdz(numer)
                ilosc = int(input("Ile sztuk przyjechało? "))
                produkt.dostawa(ilosc)
                magazyn.zapisz()
                print(f"{produkt.nazwa} po dostawie: {produkt.ilosc} szt.")
            elif wybor == "5":
                fragment = input("Fragment nazwy: ").strip()
                magazyn.pokaz(fragment)
            elif wybor == "6":
                print(f"Wartość magazynu: {magazyn.wartosc() / 100:.2f} zł")
            elif wybor == "0":
                break
            else:
                print("Wybierz numer od 0 do 6.")

        except ValueError as blad:
            print(f"Nie udało się wykonać operacji. {blad}")


if __name__ == "__main__":
    try:
        main()
    except(OSError, csv.Error, KeyError, ValueError, TypeError) as blad:
        print(f"Nie udało się dokończyć operacji. {blad}")








