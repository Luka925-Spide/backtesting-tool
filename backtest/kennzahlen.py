"""Kennzahlen, an denen man sieht, ob eine Strategie etwas taugt."""


def trefferquote(gewinne: list[float]) -> float:
    """Anteil der Trades mit Gewinn, in Prozent."""
    return 100 * sum(g > 0 for g in gewinne) / len(gewinne) if gewinne else 0.0


def rendite(start: float, ende: float) -> float:
    """Veränderung in Prozent."""
    return (ende / start - 1) * 100


def max_drawdown(werte: list[float]) -> float:
    """Größter Rückgang vom bisherigen Höchststand, in Prozent.

    Beispiel: Das Depot steigt auf 130 und fällt danach auf 65 -> 50 % Drawdown.
    """
    hoch, schlimmster = float("-inf"), 0.0
    for wert in werte:
        hoch = max(hoch, wert)
        schlimmster = max(schlimmster, (hoch - wert) / hoch * 100)
    return schlimmster


def profitfaktor(gewinne: list[float]) -> float:
    """Summe aller Gewinne geteilt durch Summe aller Verluste. Über 1 ist gut."""
    plus = sum(g for g in gewinne if g > 0)
    minus = -sum(g for g in gewinne if g < 0)
    return plus / minus if minus else float("inf")
