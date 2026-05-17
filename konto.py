"""
konto.py
========
Innehåller klasserna Konto, Sparkonto och Lönekonto.

Använder arv:
- Konto är basklass
- Sparkonto ärver från Konto (lägger till ränta)
- Lönekonto ärver från Konto (lägger till kreditgräns)
"""

from transaktion import Insättning, Uttag


class Konto:
    """
    Basklass för alla typer av konton.
    Hanterar saldo, transaktioner och grundläggande operationer.
    """

    def __init__(
        self,
        kontonummer: str,
        konto_namn: str,
        konto_agare: str,
        valuta: str = "SEK",
    ):
        self._kontonummer = kontonummer
        self._konto_namn = konto_namn
        self._konto_agare = konto_agare
        self._saldo = 0.0
        self._valuta = valuta
        self._transaktioner = []  # Lista av Transaktion-objekt

        # Minsta tillåtna saldo. För vanliga konton: 0 (kan inte gå minus)
        # Subklassen Lönekonto överskriver detta för att tillåta kredit.
        self._min_saldo = 0.0

    # --- Huvudoperationer ---

    def insättning(self, belopp: float, kategori: str = "Övrigt",
                   beskrivning: str = ""):
        """Gör en insättning till kontot."""
        transaktion = Insättning(belopp, kategori, beskrivning)
        transaktion.applicera_på(self)  # Polymorfism!
        self._transaktioner.append(transaktion)
        return transaktion

    def uttag(self, belopp: float, kategori: str = "Övrigt",
              beskrivning: str = ""):
        """Gör ett uttag från kontot."""
        transaktion = Uttag(belopp, kategori, beskrivning)
        transaktion.applicera_på(self)  # Polymorfism!
        self._transaktioner.append(transaktion)
        return transaktion

    def visa_saldo(self) -> float:
        """Returnerar nuvarande saldo."""
        return self._saldo

    def visa_historik(self) -> str:
        """Returnerar en sträng med alla transaktioner."""
        if not self._transaktioner:
            return "Inga transaktioner ännu."
        return "\n".join(str(t) for t in self._transaktioner)

    def överföring(self, till_konto: "Konto", belopp: float):
        """Överför pengar från detta konto till ett annat."""
        if till_konto is self:
            raise ValueError("Kan inte överföra till samma konto.")

        # Vi använder befintliga metoder - DRY-principen
        self.uttag(belopp, kategori="Överföring",
                   beskrivning=f"Till {till_konto._kontonummer}")
        till_konto.insättning(belopp, kategori="Överföring",
                              beskrivning=f"Från {self._kontonummer}")

    # --- JSON-lagring ---

    def till_dict(self) -> dict:
        """Konverterar kontot till en dict för JSON-lagring."""
        return {
            "typ": self.__class__.__name__,
            "kontonummer": self._kontonummer,
            "konto_namn": self._konto_namn,
            "konto_agare": self._konto_agare,
            "saldo": self._saldo,
            "valuta": self._valuta,
            "transaktioner": [t.till_dict() for t in self._transaktioner],
        }

    # --- Representation ---

    def __str__(self) -> str:
        return (
            f"[{self._kontonummer}] {self._konto_namn} "
            f"({self.__class__.__name__}) | "
            f"Ägare: {self._konto_agare} | "
            f"Saldo: {self._saldo:.2f} {self._valuta}"
        )


class Sparkonto(Konto):
    """
    Sparkonto - som ett vanligt konto, men har ränta.
    Demonstrerar arv (extends Konto) och utökad funktionalitet.
    """

    def __init__(self, kontonummer, konto_namn, konto_agare,
                 valuta="SEK", räntesats=0.02):
        # super() = anropa konstruktorn på föräldraklassen
        super().__init__(kontonummer, konto_namn, konto_agare, valuta)
        self._räntesats = räntesats  # 2% default

    def beräkna_ränta(self) -> float:
        """Beräknar och lägger till årlig ränta till saldot."""
        ränta = self._saldo * self._räntesats
        if ränta > 0:
            self.insättning(
                ränta,
                kategori="Ränta",
                beskrivning=f"Årlig ränta {self._räntesats * 100:.1f}%",
            )
        return ränta

    def till_dict(self) -> dict:
        # Hämta basdata från Konto.till_dict() och lägg till räntesats
        data = super().till_dict()
        data["räntesats"] = self._räntesats
        return data


class Lönekonto(Konto):
    """
    Lönekonto - som ett vanligt konto, men tillåter övertrassering
    upp till en viss kreditgräns. Visar polymorfism via _min_saldo.
    """

    def __init__(self, kontonummer, konto_namn, konto_agare,
                 valuta="SEK", kreditgräns=5000.0):
        super().__init__(kontonummer, konto_namn, konto_agare, valuta)
        self._kreditgräns = kreditgräns
        # Tillåt saldo att gå ner till -kreditgräns
        self._min_saldo = -kreditgräns

    def till_dict(self) -> dict:
        data = super().till_dict()
        data["kreditgräns"] = self._kreditgräns
        return data
        # Διαβάζει το JSON αρχείο και δημιουργεί Konto αντικείμενο