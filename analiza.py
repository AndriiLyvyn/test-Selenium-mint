from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

KATALOG = Path(__file__).resolve().parent


def wczytaj_sprzedaz(sciezka):
    typy = {"produkt": str, "ilosc": int, "cena_grosze": int}
    tabela = pd.read_csv(sciezka, usecols=list(typy), dtype=typy, keep_default_na=False)
    if tabela.empty:
        raise ValueError("Brak sprzedaży. Sprzedaj produkt/y w magazyn.py")
    tabela["produkt"] = tabela["produkt"].str.strip()  # "   kubek   " -> "kubek"
    if (tabela["produkt"] == "").any():
        raise ValueError("Brak nazwy produktu")
    for kolumna in ["ilosc", "cena_grosze"]:
        if (tabela[kolumna] <= 0).any():
            raise ValueError(f"W kolumnie {kolumna} podaj liczby dodatnie")
    tabela["wartosc_grosze"] = tabela["ilosc"] * tabela["cena_grosze"]
    return tabela


def ranking_produktow(tabela):
    sumy = tabela.groupby("produkt")["wartosc_grosze"].sum()
    return sumy.sort_values(ascending=False)


def przygotuj_raport(tabela, ranking):
    sztuki = tabela["ilosc"].sum()
    przychod = tabela["wartosc_grosze"].sum()
    linie = [
        f"Transakcje: {len(tabela)}",
        f"Sprzedane sztuki: {sztuki}",
        f"Przychód: {przychod / 100:.2f} zł",
        "Ranking produktów:"
    ]
    for produkt, grosze in ranking.items():
        linie.append(f"{produkt}: {grosze / 100:.2f} zł")
    return "\n".join(linie)


def zapisz_wykres(ranking, sciezka):
    plt.bar(ranking.index , ranking/100)
    plt.title("Przychod według produktu")
    plt.ylabel("Przychod (zł)")
    plt.tight_layout()
    plt.savefig(sciezka)
    plt.close()

def wykonaj_analize(katalog):
    tabela= wczytaj_sprzedaz(katalog/"sprzedaz.csv")
    ranking= ranking_produktow(tabela)
    raport= przygotuj_raport(tabela, ranking)
    (katalog/ 'raport.txt').write_text(raport, encoding="utf-8")
    zapisz_wykres(ranking,katalog / "wykres.png")
    print(raport)

if __name__ == "__main__":
    try:
        wykonaj_analize(KATALOG)

    except FileNotFoundError:
        print("Najwpier uruchom magazyn.py sprzedaż")
    except(ValueError,OSError)as blad:
        print(f"Blad anlizy: {blad}")

