import pytest
from main import Magazyn
from analiza import wczytaj_sprzedaz,ranking_produktow, wykonaj_analize

def zapisz_csv(tmp_path,wiersze):
    plik =tmp_path /"sprzedaz.csv"
    naglowek='produkt,ilosc,cena_grosze\n'
    plik.write_text(naglowek +wiersze, encoding="utf-8")
    return plik

def test_wartosci_zakupu(tmp_path):
    plik= zapisz_csv(tmp_path, 'Kubek,2,1500\n')
    tabela = wczytaj_sprzedaz(plik)
    assert  tabela["wartosc_grosze"].sum()==3000

def test_brak_sprzedazy(tmp_path):
    plik=zapisz_csv(tmp_path,"")
    with pytest.raises(ValueError, match="Brak sprzedaży"):
        wczytaj_sprzedaz(plik)

def test_ujemna_ilosc(tmp_path):
    plik = zapisz_csv(tmp_path, "Kubek,-1,1500\n")
    with pytest.raises(ValueError, match="ilosc"):
        wczytaj_sprzedaz(plik)

def test_od_sprzedazy_do_raportu(tmp_path):
    magazyn = Magazyn(tmp_path)
    magazyn.sprzedaj(1,2) #dwa kubki po 1500, czyli 3000, ale to w groszach
    magazyn.sprzedaj(3,1) #jedna myszka po 4900, to w groszach
    wykonaj_analize(tmp_path)
    raport = (tmp_path / "raport.txt").read_text(encoding="utf-8")
    assert "Transakcje: 2" in raport
    assert "Sprzedane sztuki: 3" in raport
    assert "Przychód: 79.00 zł" in raport #a w raporcie mamy w złotowkach
    assert (tmp_path / "wykres.png").is_file()


def test_od_sprzedazy_do_raportu(tmp_path):
    magazyn = Magazyn(tmp_path)
    magazyn.sprzedaj(1,2) #dwa kubki po 1500, czyli 3000, ale to w groszach
    magazyn.sprzedaj(3,1) #jedna myszka po 4900, to w groszach
    wykonaj_analize(tmp_path)
    raport = (tmp_path / "raport.txt").read_text(encoding="utf-8")
    assert "Transakcje: 2" in raport
    assert "Sprzedane sztuki: 3" in raport
    assert "Przychód: 79.00 zł" in raport #a w raporcie mamy w złotowkach
    assert (tmp_path / "wykres.png").is_file()


