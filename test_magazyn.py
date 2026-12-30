from datetime import date, timedelta
import pytest
from main import Magazyn, Produkt, ProduktSpozywczy

#test 1.
def test_dostawa():
    kubek = Produkt("Kubek", 1500, 20) #etap 1. Arrange (przygotuj dane)
    kubek.dostawa(3) #etap 2. Act (wykonaj czynność)
    assert kubek.ilosc == 23 #etap 3. Assert (sprzawdź wynik)

#test 2.
def test_sprzedaz():
    kubek = Produkt("Kubek", 1500, 20) #etap 1. Arrange (przygotuj dane)
    kwota = kubek.sprzedaj(2) #etap 2. Act (wykonaj czynność)
    assert kwota == 3000 #etap 3. Assert (sprzawdź wynik)
    assert kubek.ilosc == 18 #etap 3. Assert (sprzawdź wynik)

#test 3.
@pytest.mark.parametrize("ile", [0, -1, 21])
def test_bledna_liczba_sztuk(ile):
    kubek = Produkt("Kubek", 1500, 20) #etap 1. Arrange (przygotuj dane)
    with pytest.raises(ValueError): #jezeli bledne zamowienie przejdzie to info DID NOT RAISE
        kubek.sprzedaj(ile)
    assert kubek.ilosc == 20 #stok nie powinien sie zmienic po odrzuceniu sprzedazy


#test 4.
def test_rabat_vip():
    kubek = Produkt("Kubek", 1500, 20) #etap 1. Arrange (przygotuj dane)
    kwota_vip = kubek.sprzedaj(2, vip=True) #etap 2. Act (wykonaj czynność)
    assert kwota_vip == 2700 #etap 3. Assert (sprzawdź wynik) dla klienta vip, ktory kupuje 2 szt
    assert kubek.cena_dla() == 1500 #etap 3. Assert (sprzawdź wynik) dla klienta standard cena jednostkowa czy sie nie zmienila

#test 5.
def test_przeterminowana_kawa():
    wczoraj = date.today() - timedelta(days=1)
    kawa = ProduktSpozywczy("Kawa", 2500, 30, wczoraj)
    with pytest.raises(ValueError, match="termin"):
        kawa.sprzedaj(1)
    assert kawa.ilosc == 30

#test 6.

def test_stan_po_ponownym_otwarciu(tmp_path):
    magazyn = Magazyn(tmp_path)
    magazyn.sprzedaj(1, 2)
    magazyn.sprzedaj(3, 1)
    ponownie = Magazyn(tmp_path)
    assert ponownie.znajdz(1).ilosc == 18
    assert ponownie.znajdz(3).ilosc == 14

#W test_magazyn.py sprawdzamy osobno kwotę w groszach i stan po sprzedaży.
def test_sprzedaz_ostatniego_zeszytu_kwota(tmp_path):
    magazyn = Magazyn(tmp_path)
    zeszyt = Produkt("Zeszyt", 3200, 1)
    numer = magazyn.dodaj(zeszyt)

    kwota = magazyn.sprzedaj(numer, 1)

    assert kwota == 3200


def test_sprzedaz_ostatniego_zeszytu_stan(tmp_path):
    magazyn = Magazyn(tmp_path)
    zeszyt = Produkt("Zeszyt", 3200, 1)
    numer = magazyn.dodaj(zeszyt)

    magazyn.sprzedaj(numer, 1)

    assert zeszyt.ilosc == 0