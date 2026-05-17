"""
transaktion.py
==============
Innehåller klasser för olika typer av transaktioner.

Använder arv och polymorfism:
- Transaktion är en abstrakt basklass
- Insättning och Uttag ärver från Transaktion
- Varje subklass implementerar applicera_på() på sitt eget sätt
"""

from datetime import datetime


class Transaktion:
    """
    Basklass för alla transaktioner.

    Subklasser MÅSTE implementera metoden applicera_på(konto).
    """

    # Klassattribut - default-tecken som subklasser överskriver
    _tecken = "?"

    def __init__(self, belopp: float, kategori: str, beskrivning: str = ""):
        # Validering: ett belopp får inte vara noll eller negativt
        if belopp <= 0:
            raise ValueError("Beloppet måste vara större än 0.")

        self._belopp = belopp
        self._kategori = kategori
        self._beskrivning = beskrivning
        self._datum = datetime.now()  # Automatiskt - inte från användaren

    def applicera_på(self, konto):
        """
        Polymorfisk metod.
        Varje subklass (Insättning, Uttag) implementerar denna olika.
        Om man försöker använda basklassen direkt - fel!
        """
        raise NotImplementedError(
            "Subklassen måste implementera applicera_på()"
        )

    def till_dict(self) -> dict:
        """Konverterar transaktionen till en dict för JSON-lagring."""
        return {
            "typ": self.__class__.__name__,  # "Insättning" eller "Uttag"
            "belopp": self._belopp,
            "kategori": self._kategori,
            "beskrivning": self._beskrivning,
            "datum": self._datum.isoformat(),
        }

    def __str__(self) -> str:
        datum_str = self._datum.strftime("%Y-%m-%d %H:%M")
        typ = self.__class__.__name__
        return (
            f"{datum_str} | {typ:11} | "
            f"{self._tecken}{self._belopp:>9.2f} | "
            f"{self._kategori:10} | {self._beskrivning}"
        )


class Insättning(Transaktion):
    """En insättning ökar saldot på ett konto."""

    _tecken = "+"  # Polymorfism via klassattribut

    def applicera_på(self, konto):
        """Lägger till beloppet till kontots saldo."""
        konto._saldo += self._belopp


class Uttag(Transaktion):
    """
    Ett uttag minskar saldot på ett konto.
    Kastar ValueError om saldot är otillräckligt.
    """

    _tecken = "-"

    def applicera_på(self, konto):
        """Drar av beloppet från kontots saldo, om det finns täckning."""
        # Kontrollera att uttaget inte underskrider min-saldo
        # (för Lönekonto kan _min_saldo vara negativt)
        if konto._saldo - self._belopp < konto._min_saldo:
            raise ValueError(
                f"Otillräckligt saldo. "
                f"Tillgängligt: {konto._saldo:.2f} {konto._valuta}, "
                f"försökte ta ut: {self._belopp:.2f} {konto._valuta}"
            )
        konto._saldo -= self._belopp