from dataclasses import dataclass, field


@dataclass
class Konto:
    """Przechowuje dane jednego konta bankowego.
    dataclass auto generuje __init__, __repr__ i __eq__.
    """
    numer: str  # unikalny numer konta np PL001
    wlasciciel: str  # imię i nazwisko
    saldo: float = 0.0  # saldo domyslnie 0

    def __str__(self):
        # dunder __str__ — czytelny opis konta dla użytkownika
        return f"[{self.numer}] {self.wlasciciel} | Saldo: {self.saldo:.2f} PLN"



# Użytkownik (abstrakcja)


class Uzytkownik:
    """Klasa dla wszystkich użytk systemu.
    Hermetyzacja: hasło przechowywane w _haslo czyli konwencja 'chroń'.
    Polimorfizm: każda podklasa bedzie nadpisywala metode menu().
    """

    def __init__(self, login: str, haslo: str):
        self.login = login
        self._haslo = haslo  # chroniony

    def weryfikuj(self, haslo: str) -> bool:
        """Sprawdza, czy podane hasło jest poprawne."""
        return self._haslo == haslo

    def menu(self):
        """Każda podklasa MUSI nadpisać """
        raise NotImplementedError("Podklasa musi zaimplementować menu()")



class Konsument(Uzytkownik):
    """
    Dziedziczy po Uzytkowniku.
    """

    def __init__(self, login: str, haslo: str, konto: Konto):
        super().__init__(login, haslo)  #konstruktor uzytkownika
        self.konto = konto

    def pokaz_saldo(self):
        """Wyswietla aktualne saldo konta"""
        print(f"\n  Twoje konto: {self.konto}")

    def wplata(self, kwota: float):
        """Wpłata środkoow na konto. Walidacja: kwota musi być > 0."""
        if kwota <= 0:
            print("  Błąd: kwota musi być większa od zera.")
            return
        self.konto.saldo += kwota
        print(f"  Wpłacono {kwota:.2f} PLN. Nowe saldo: {self.konto.saldo:.2f} PLN")

    def wyplata(self, kwota: float):
        """Wyplata środkow. Walidacja: kwota > 0 i czu wystarczy saldo"""
        if kwota <= 0:
            print("  Błąd: kwota musi być większa od zera.")
            return
        if kwota > self.konto.saldo:
            print(f"  Błąd: brak wystarczających środków (saldo: {self.konto.saldo:.2f} PLN).")
            return
        self.konto.saldo -= kwota
        print(f"  Wypłacono {kwota:.2f} PLN. Nowe saldo: {self.konto.saldo:.2f} PLN")

    def przelew(self, odbiorca_konto: Konto, kwota: float):
        """Przelew na inne konto. dzialanie jak wypłata + wpłata."""
        if kwota <= 0:
            print("  Błąd: kwota musi być większa od zera.")
            return
        if kwota > self.konto.saldo:
            print(f"  Błąd: brak wystarczających środków.")
            return
        self.konto.saldo -= kwota
        odbiorca_konto.saldo += kwota
        print(f"  Przelano {kwota:.2f} PLN na konto {odbiorca_konto.numer} ({odbiorca_konto.wlasciciel}).")
        print(f"  Twoje nowe saldo: {self.konto.saldo:.2f} PLN")

    def menu(self):
        """Nadpisana metoda menu """
        print(f"\n  === MENU KONSUMENTA ({self.login}) ===")
        print("  1. Sprawdź saldo")
        print("  2. Wpłać środki")
        print("  3. Wypłać środki")
        print("  4. Zrób przelew")
        print("  0. Wyloguj")


# Bankier


class Bankier(Uzytkownik):
    """ ma dostęp do wszystkich kont.
    Dziedziczy po Uzytkowniku, otrzymuje listę wszystkich kont.
    """

    def __init__(self, login: str, haslo: str, wszystkie_konta: list[Konto]):
        super().__init__(login, haslo)
        self._konta = wszystkie_konta  # referencja do listy kont w banku

    def pokaz_wszystkich(self):
        """Wyświetla wszystkie konta. Używa list comprehension."""
        print("\n  === WSZYSCY KLIENCI ===")
        # list comprehension — tworzy sformatowane wyswietlenie uzytkownikow

        #zmienis wwszystkie konta na tekst i spr czy cos jest i wyswietla
        linie = [f"  {k}" for k in self._konta]
        if not linie:
            print("  Brak klientów w systemie.")
        else:
            print("\n".join(linie)) # tu lacze wszystkie linie uzytkownikow w liste

    def sortuj_po_saldzie(self, malejaco: bool = True):
        """Sortuje klientów wg salda.

        reverse=True  czyli od największego salda.
        """
        posortowane = sorted(
            self._konta,
            key=lambda k: k.saldo,  # wyciąga saldo z konta jako klucz
            reverse=malejaco
        )
        kierunek = "malejąco" if malejaco else "rosnąco"
        print(f"\n  === KLIENCI POSORTOWANI WG SALDA ({kierunek}) ===")
        for k in posortowane:
            print(f"  {k}")

    def szukaj(self, fraza: str):
        """wyszukiwanie klientów po frazie w nazwisku lub numerze konta.

        """
        fraza_lower = fraza.lower()
        # filter zwraca to co lambda decyduje, czy konto pasuje
        wyniki = list(filter(
            lambda k: fraza_lower in k.wlasciciel.lower()
                      or fraza_lower in k.numer.lower(),
            self._konta
        ))
        print(f"\n  === WYNIKI WYSZUKIWANIA dla '{fraza}' ===")
        if not wyniki:
            print("  Nie znaleziono pasujących klientów.")
        else:
            for k in wyniki:
                print(f"  {k}")

    def menu(self):
        """Nadpisana metoda menu   """
        print(f"\n  === MENU BANKIERA ({self.login}) ===")
        print("  1. Pokaż wszystkich klientów")
        print("  2. Sortuj klientów wg salda")
        print("  3. Wyszukaj klienta")
        print("  0. Wyloguj")






class Bank:
    """
    Przechowuje listę użytkowników i kont, obsługuje logowanie.
     ma listę użytkowników i kont.
    """

    def __init__(self, nazwa: str):
        self.nazwa = nazwa
        self._uzytkownicy: list[Uzytkownik] = []  # lista wszystkich użytkowników
        self._konta: list[Konto] = []  # lista wszystkich kont

    def dodaj_uzytkownika(self, uzytkownik: Uzytkownik):
        """dodaje nowego użytkownika w systemie."""
        self._uzytkownicy.append(uzytkownik)
        # Jeśli to konsument, to też jego konto
        if isinstance(uzytkownik, Konsument):
            self._konta.append(uzytkownik.konto)

    def znajdz_konto(self, numer: str) -> Konto | None:
        """Wyszukuje konto po numerze.
        za pomoca next()  ulatwia szukanie pierwszego pasującego.
        """
        return next((k for k in self._konta if k.numer == numer), None)

    def zaloguj(self, login: str, haslo: str) -> Uzytkownik | None:
        """  szuka użytkownika po loginie i weryfikuje hasło
        filter + lambda
        """
        pasujacy = list(filter(
            lambda u: u.login == login,
            self._uzytkownicy
        ))
        if not pasujacy:
            return None
        uzytkownik = pasujacy[0]
        if uzytkownik.weryfikuj(haslo):
            return uzytkownik
        return None



#  FUNKCJE POMOCNICZE


def pobierz_liczbe(komunikat: str) -> float | None:
    """ pyta o kwotę i waliduje wejście.
    Zwraca float lub None przy niepoprawnym wejściu.
    """
    try:
        return float(input(komunikat))
    except ValueError:
        print("  Błąd: podaj poprawną liczbę.")
        return None


def wyczysc_ekran():
    """Oddziela sekcje wizualnie — linia separatora."""
    print("\n" + "─" * 45)



#  PĘTLE MENU


def menu_konsumenta(konsument: Konsument, bank: Bank):
    """Obsługuje sesję zalogowanego konsumenta."""
    while True:
        konsument.menu()  # polimorfizm — metoda odpowiednia dla roli
        wybor = input("\n  Twój wybór: ").strip()

        if wybor == "1":
            konsument.pokaz_saldo()

        elif wybor == "2":
            kwota = pobierz_liczbe("  Kwota do wpłaty: ")
            if kwota is not None:
                konsument.wplata(kwota)

        elif wybor == "3":
            kwota = pobierz_liczbe("  Kwota do wypłaty: ")
            if kwota is not None:
                konsument.wyplata(kwota)

        elif wybor == "4":
            numer = input("  Numer konta odbiorcy (np. PL002): ").strip()
            odbiorca = bank.znajdz_konto(numer)
            if odbiorca is None:
                print("  Błąd: nie znaleziono konta o podanym numerze.")
            elif odbiorca.numer == konsument.konto.numer:
                print("  Błąd: nie możesz przelać pieniędzy na własne konto.")
            else:
                kwota = pobierz_liczbe(f"  Kwota przelewu do {odbiorca.wlasciciel}: ")
                if kwota is not None:
                    konsument.przelew(odbiorca, kwota)

        elif wybor == "0":
            print(f"\n  Do widzenia, {konsument.login}!")
            break

        else:
            print("  Nieznana opcja. Spróbuj ponownie.")

        wyczysc_ekran()


def menu_bankiera(bankier: Bankier):
    """Obsługuje sesję zalogowanego bankiera."""
    while True:
        bankier.menu()  # polimorfizm
        wybor = input("\n  Twój wybór: ").strip()

        if wybor == "1":
            bankier.pokaz_wszystkich()

        elif wybor == "2":
            print("  Sortuj: 1 = malejąco (największe salda pierwsze)")
            print("          2 = rosnąco  (najmniejsze salda pierwsze)")
            sub = input("  Wybór: ").strip()
            if sub == "1":
                bankier.sortuj_po_saldzie(malejaco=True)
            elif sub == "2":
                bankier.sortuj_po_saldzie(malejaco=False)
            else:
                print("  Nieznana opcja.")

        elif wybor == "3":
            fraza = input("  Wpisz frazę (nazwisko lub numer konta): ").strip()
            if fraza:
                bankier.szukaj(fraza)
            else:
                print("  Fraza nie może być pusta.")

        elif wybor == "0":
            print(f"\n  Do widzenia, {bankier.login}!")
            break

        else:
            print("  Nieznana opcja. Spróbuj ponownie.")

        wyczysc_ekran()





def ekran_logowania(bank: Bank):
    """ pyta o login i hasło."""

    print(f"  ║  Witaj w systemie: {bank.nazwa:<13}║")


    while True:
        print("\n  Wpisz 'q' aby wyjść z programu.")
        login = input("  Login: ").strip()
        if login.lower() == "q":
            print("\n  Zamykanie systemu. Do zobaczenia!\n")
            break

        haslo = input("  Hasło: ").strip()
        uzytkownik = bank.zaloguj(login, haslo)

        if uzytkownik is None:
            print("  Błąd: niepoprawny login lub hasło.")
            continue

        print(f"\n  Zalogowano jako: {login}")
        wyczysc_ekran()

        # spr typ i przekazuje  do odpowiedniego menu
        if isinstance(uzytkownik, Bankier):
            menu_bankiera(uzytkownik)
        elif isinstance(uzytkownik, Konsument):
            menu_konsumenta(uzytkownik, bank)

        wyczysc_ekran()



#   dane startowe


def stworz_bank() -> Bank:
    """ funkcja konfiguracyjna.
    """
    bank = Bank("PyBank")


    konta = [
        Konto("PL001", "Aleksandra Kap", 12350.75),
        Konto("PL002", "Tomasz Lon", 3200.00),
        Konto("PL003", "Maria Wen", 870.50),
        Konto("PL004", "Piotr Zan", 45000.00),
    ]

    #   konsument  — każdy ma swoje konto (kompozycja)
    konsumenci = [
        Konsument("anna", "pass1", konta[0]),
        Konsument("tomek", "pass2", konta[1]),
        Konsument("maria", "pass3", konta[2]),
        Konsument("piotrek", "pass4", konta[3]),
    ]

    # Bankier otrzymuje referencję do listy wszystkich kont
    bankier = Bankier("admin", "admin123", konta)

    # rejestracja wszystkich uzytk
    for k in konsumenci:
        bank.dodaj_uzytkownika(k)
    bank.dodaj_uzytkownika(bankier)

    return bank



#  PUNKT WEJŚCIA


if __name__ == "__main__":
    bank = stworz_bank()
    ekran_logowania(bank)