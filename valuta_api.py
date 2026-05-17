"""
valuta_api.py
=============
Hanterar kommunikation med Frankfurter API för valutakurser.

Frankfurter använder data från Europeiska centralbanken (ECB).
Inget API-key krävs - öppen och gratis.
Dokumentation: https://frankfurter.dev/
"""

import requests

FRANKFURTER_URL = "https://api.frankfurter.dev/v1/latest"


def hämta_växelkurs(från_valuta: str, till_valuta: str) -> float:
    """
    Hämtar växelkursen från Frankfurter API.

    Args:
        från_valuta: Valutakod, t.ex. "SEK"
        till_valuta: Valutakod, t.ex. "EUR"

    Returns:
        float: växelkursen (1 enhet av från_valuta = X enheter av till_valuta)

    Raises:
        ConnectionError: om API inte svarar
        ValueError: om valutakoden är ogiltig
    """
    # Om man konverterar till samma valuta - ingen API-anrop behövs
    if från_valuta == till_valuta:
        return 1.0

    try:
        respons = requests.get(
            FRANKFURTER_URL,
            params={"base": från_valuta, "symbols": till_valuta},
            timeout=10,  # vänta max 10 sekunder
        )
        respons.raise_for_status()  # Kasta fel om HTTP-status är 4xx/5xx
    except requests.exceptions.Timeout:
        raise ConnectionError("API-anropet tog för lång tid (timeout).")
    except requests.exceptions.RequestException as e:
        raise ConnectionError(f"Kunde inte kontakta Frankfurter API: {e}")

    data = respons.json()

    # Validera att svaret innehåller den valuta vi efterfrågade
    if "rates" not in data or till_valuta not in data["rates"]:
        raise ValueError(
            f"Ogiltig valutakod eller ingen kurs funnen för: {till_valuta}"
        )

    return data["rates"][till_valuta]


def konvertera(belopp: float, från_valuta: str, till_valuta: str) -> float:
    """
    Konverterar ett belopp från en valuta till en annan.

    Returns:
        float: det konverterade beloppet
    """
    kurs = hämta_växelkurs(från_valuta, till_valuta)
    return belopp * kurs