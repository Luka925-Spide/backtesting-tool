"""Die Handelsstrategie: Kreuzung von zwei gleitenden Durchschnitten.

Ein gleitender Durchschnitt (SMA) über 20 Tage ist der Mittelwert der
letzten 20 Schlusskurse. Er glättet die Kurve.

- Kaufsignal:   der kurze SMA kreuzt den langen SMA von unten nach oben
- Verkaufsignal: der kurze SMA kreuzt den langen SMA von oben nach unten
"""

KAUFEN = 1
VERKAUFEN = -1
NICHTS = 0


def sma(werte: list[float], laenge: int) -> list[float | None]:
    """Gleitender Durchschnitt. Die ersten laenge-1 Werte sind None (zu wenig Daten)."""
    ergebnis, summe = [], 0.0
    for i, wert in enumerate(werte):
        summe += wert
        if i >= laenge:
            summe -= werte[i - laenge]
        ergebnis.append(summe / laenge if i >= laenge - 1 else None)
    return ergebnis


def signale(kurse: list[float], kurz: int = 20, lang: int = 50) -> list[int]:
    """Gibt pro Tag KAUFEN, VERKAUFEN oder NICHTS zurück."""
    if kurz >= lang:
        raise ValueError("Der kurze Durchschnitt muss kürzer sein als der lange")
    s_kurz, s_lang = sma(kurse, kurz), sma(kurse, lang)
    ergebnis = [NICHTS] * len(kurse)
    for i in range(1, len(kurse)):
        if None in (s_kurz[i - 1], s_lang[i - 1]):
            continue
        vorher_drueber = s_kurz[i - 1] > s_lang[i - 1]
        jetzt_drueber = s_kurz[i] > s_lang[i]
        if jetzt_drueber and not vorher_drueber:
            ergebnis[i] = KAUFEN
        elif vorher_drueber and not jetzt_drueber:
            ergebnis[i] = VERKAUFEN
    return ergebnis
