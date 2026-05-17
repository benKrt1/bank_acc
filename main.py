"""
main.py
=======
Huvudprogrammet med CLI-meny för personlig ekonomi.
Kopplar ihop allt: konton, transaktioner, JSON-lagring och valuta-API.
"""

import json
import os
from datetime import datetime

from konto import Konto, Sparkonto, Lönekonto
from transaktion import Insättning, Uttag
from valuta_api import konvertera


DATAFIL = "konton.json"


# =========================================================================
# JSON-lagring
# =========================================================================

def spara_konton(konton: list):
    """Sparar alla konton till JSON-fil."""
    data = [k.till_dict() for k in konton]
    try:
        with open(DATAFIL, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"✓ Sparade {len(konton)} konton till {DATAFIL}")
    except IOError as e:
        print(f"⚠ Kunde inte spara filen: {e}")


def _ladda_transaktion(d: dict):
    """Hjälpfunktion: skapar en Transaktion från en dict."""
    typ = d["typ"]
    if typ == "Insättning":
        t = Insättning(d["belopp"], d["kategori"], d.get("beskrivning", ""))
    elif typ == "Uttag":
        t = Uttag(d["belopp"], d["kategori"], d.get("beskrivning", ""))
    else:
        return None
    # Återställ originaldatum (annars sätts det till "nu")
    t._datum = datetime.fromisoformat(d["datum"])
    return t


def ladda_konton() -> list:
    """Laddar konton från JSON-fil. Returnerar tom lista om filen saknas."""
    if not os.path.exists(DATAFIL):
        return []

    try:
        with open(DATAFIL, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"⚠ Kunde inte läsa {DATAFIL}: {e}")
        return []

    konton = []
    for d in data:
        typ = d["typ"]
        # Återskapa rätt typ av konto baserat på "typ"-fältet
        if typ == "Sparkonto":
            k = Sparkonto(
                d["kontonummer"], d["konto_namn"], d["konto_agare"],
                d["valuta"], d.get("räntesats", 0.02),
            )
        elif typ == "Lönekonto":
            k = Lönekonto(
                d["kontonummer"], d["konto_namn"], d["konto_agare"],
                d["valuta"], d.get("kreditgräns", 5000),
            )
        else:
            k = Konto(
                d["kontonummer"], d["konto_namn"], d["konto_agare"],
                d["valuta"],
            )
        # Återställ saldo direkt (utan att skapa nya transaktioner)
        k._saldo = d["saldo"]
        # Återladda transaktioner
        for td in d.get("transaktioner", []):
            t = _ladda_transaktion(td)
            if t is not None:
                k._transaktioner.append(t)
        konton.append(k)

    return konton


# =========================================================================
# CLI-meny
# =========================================================================

def visa_meny():
    print("\n" + "=" * 50)
    print("        PERSONLIG EKONOMI")
    print("=" * 50)
    print(" 1. Visa alla konton")
    print(" 2. Skapa nytt konto")
    print(" 3. Gör insättning")
    print(" 4. Gör uttag")
    print(" 5. Överföring mellan konton")
    print(" 6. Visa transaktionshistorik")
    print(" 7. Konvertera saldo till annan valuta")
    print(" 8. Beräkna ränta (endast Sparkonto)")
    print(" 9. Spara och avsluta")
    print("=" * 50)


def välj_konto(konton: list, prompt: str = "Välj konto (nummer): "):
    """Visar lista av konton och låter användaren välja ett."""
    if not konton:
        print("⚠ Inga konton finns. Skapa ett först (alternativ 2).")
        return None
    print()
    for i, k in enumerate(konton, 1):
        print(f"  {i}. {k}")
    val = input(prompt).strip()
    try:
        idx = int(val) - 1
        if 0 <= idx < len(konton):
            return konton[idx]
    except ValueError:
        pass
    print("⚠ Ogiltigt val.")
    return None


def fråga_belopp(prompt: str = "Belopp: ") -> float:
    """Frågar efter ett belopp och validerar att det är ett positivt tal."""
    val = input(prompt).strip().replace(",", ".")
    belopp = float(val)  # kan kasta ValueError
    if belopp <= 0:
        raise ValueError("Beloppet måste vara större än 0.")
    return belopp


# =========================================================================
# Hanterare för varje menyval
# =========================================================================

def hantera_skapa_konto(konton: list):
    print("\nTyp av konto:")
    print("  1. Vanligt konto")
    print("  2. Sparkonto (med ränta)")
    print("  3. Lönekonto (med kreditgräns)")
    typ = input("Val: ").strip()

    kontonummer = input("Kontonummer: ").strip()
    if not kontonummer:
        print("⚠ Kontonummer får inte vara tomt.")
        return
    # Kontrollera unikhet
    if any(k._kontonummer == kontonummer for k in konton):
        print("⚠ Detta kontonummer finns redan.")
        return

    namn = input("Kontonamn (t.ex. 'Mitt sparkonto'): ").strip()
    ägare = input("Ägarens namn: ").strip()
    valuta = input("Valuta (default SEK): ").strip().upper() or "SEK"

    if typ == "2":
        k = Sparkonto(kontonummer, namn, ägare, valuta)
    elif typ == "3":
        k = Lönekonto(kontonummer, namn, ägare, valuta)
    else:
        k = Konto(kontonummer, namn, ägare, valuta)

    konton.append(k)
    print(f"✓ Skapade: {k}")


def hantera_insättning(konton: list):
    k = välj_konto(konton)
    if k is None:
        return
    belopp = fråga_belopp()
    kategori = input("Kategori (t.ex. lön, gåva, övrigt): ").strip() or "Övrigt"
    beskrivning = input("Beskrivning (valfritt): ").strip()
    k.insättning(belopp, kategori, beskrivning)
    print(f"✓ Insättning klar. Nytt saldo: {k.visa_saldo():.2f} {k._valuta}")


def hantera_uttag(konton: list):
    k = välj_konto(konton)
    if k is None:
        return
    belopp = fråga_belopp()
    kategori = input("Kategori (t.ex. mat, hyra, övrigt): ").strip() or "Övrigt"
    beskrivning = input("Beskrivning (valfritt): ").strip()
    k.uttag(belopp, kategori, beskrivning)
    print(f"✓ Uttag klart. Nytt saldo: {k.visa_saldo():.2f} {k._valuta}")


def hantera_överföring(konton: list):
    print("FRÅN konto:")
    från = välj_konto(konton)
    if från is None:
        return
    print("\nTILL konto:")
    till = välj_konto(konton)
    if till is None:
        return
    belopp = fråga_belopp()
    från.överföring(till, belopp)
    print(f"✓ Överföring klar.")
    print(f"  {från._konto_namn}: {från.visa_saldo():.2f} {från._valuta}")
    print(f"  {till._konto_namn}: {till.visa_saldo():.2f} {till._valuta}")


def hantera_historik(konton: list):
    k = välj_konto(konton)
    if k is None:
        return
    print(f"\n--- Historik för {k._konto_namn} ---")
    print(k.visa_historik())


def hantera_konvertering(konton: list):
    k = välj_konto(konton)
    if k is None:
        return
    till_valuta = input(
        "Konvertera till valuta (t.ex. EUR, USD, GBP): "
    ).strip().upper()
    if not till_valuta:
        print("⚠ Du måste ange en valuta.")
        return
    konverterat = konvertera(k.visa_saldo(), k._valuta, till_valuta)
    print(
        f"\nSaldo: {k.visa_saldo():.2f} {k._valuta} "
        f"= {konverterat:.2f} {till_valuta}"
    )


def hantera_ränta(konton: list):
    k = välj_konto(konton)
    if k is None:
        return
    if not isinstance(k, Sparkonto):
        print("⚠ Det här är inte ett Sparkonto.")
        return
    ränta = k.beräkna_ränta()
    print(f"✓ Ränta tillagd: {ränta:.2f} {k._valuta}")
    print(f"  Nytt saldo: {k.visa_saldo():.2f} {k._valuta}")


# =========================================================================
# Huvudloop
# =========================================================================

def main():
    print("Välkommen till Personlig Ekonomi!")
    konton = ladda_konton()
    print(f"✓ Laddade {len(konton)} konto(n) från {DATAFIL}.")

    # Dispatch-tabell: kopplar menyval till funktion
    åtgärder = {
        "2": hantera_skapa_konto,
        "3": hantera_insättning,
        "4": hantera_uttag,
        "5": hantera_överföring,
        "6": hantera_historik,
        "7": hantera_konvertering,
        "8": hantera_ränta,
    }

    while True:
        visa_meny()
        val = input("Välj alternativ: ").strip()

        try:
            if val == "1":
                if not konton:
                    print("Inga konton finns.")
                else:
                    print()
                    for k in konton:
                        print(f"  {k}")
            elif val == "9":
                spara_konton(konton)
                print("Hej då!")
                break
            elif val in åtgärder:
                åtgärder[val](konton)
            else:
                print("⚠ Ogiltigt val. Försök igen.")

        except ValueError as e:
            # Hanterar fel från float-konvertering, otillräckligt saldo,
            # ogiltig valutakod osv.
            print(f"⚠ Fel: {e}")
        except ConnectionError as e:
            # Fel från valuta_api (nätverket, timeout)
            print(f"⚠ Nätverksfel: {e}")
        except KeyboardInterrupt:
            print("\nAvbruten. Sparar...")
            spara_konton(konton)
            break
        except Exception as e:
            # Sista skyddsnätet - oväntade fel
            print(f"⚠ Oväntat fel: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()