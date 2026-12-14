"""Startpunkt: python -m backtest

Beispiele:
    python -m backtest --beispiel                      erfundene Kurse
    python -m backtest --daten meine_kurse.csv         eigene Kursdaten
    python -m backtest --beispiel --modus risiko --prozent 2 --stop 5
"""

import argparse

from . import kennzahlen as kz
from .daten import erzeuge_beispielkurse, lade_csv
from .engine import backtest
from .grafik import zeichne


def main(argv=None):
    p = argparse.ArgumentParser(description="Backtesting einer SMA-Kreuzungsstrategie")
    quelle = p.add_mutually_exclusive_group(required=True)
    quelle.add_argument("--daten", help="CSV mit date und close")
    quelle.add_argument("--beispiel", action="store_true", help="erfundene Beispielkurse nutzen")
    p.add_argument("--kurz", type=int, default=20, help="Tage für den kurzen Durchschnitt")
    p.add_argument("--lang", type=int, default=50, help="Tage für den langen Durchschnitt")
    p.add_argument("--modus", choices=["einsatz", "risiko"], default="risiko",
                   help="einsatz: Prozent des Depots investieren, risiko: Prozent des Depots maximal verlieren")
    p.add_argument("--prozent", type=float, default=1, help="Prozent für Einsatz oder Risiko pro Trade")
    p.add_argument("--stop", type=float, default=8, help="Stop-Loss in Prozent unter Einstieg")
    p.add_argument("--kapital", type=float, default=10_000, help="Startkapital in Euro")
    p.add_argument("--gebuehr", type=float, default=1.0, help="Gebühr pro Kauf und Verkauf")
    p.add_argument("--bild", default="ergebnis.png")
    a = p.parse_args(argv)

    tage = erzeuge_beispielkurse() if a.beispiel else lade_csv(a.daten)
    erg = backtest(tage, a.kurz, a.lang, a.prozent / 100, a.stop / 100, a.kapital, a.gebuehr, a.modus)
    gewinne = [t.gewinn for t in erg.trades]

    print(f"Zeitraum:          {tage[0].datum} bis {tage[-1].datum} ({len(tage)} Handelstage)")
    if a.beispiel:
        print("Daten:             ERFUNDENE Beispielkurse, kein echter Index")
    regel = "Einsatz" if a.modus == "einsatz" else "max. Verlust"
    print(f"Strategie:         SMA {a.kurz}/{a.lang}, {regel} {a.prozent:g} % pro Trade, Stop {a.stop:g} %")
    print(f"Trades:            {len(erg.trades)}")
    print(f"Trefferquote:      {kz.trefferquote(gewinne):.1f} %")
    print(f"Profitfaktor:      {kz.profitfaktor(gewinne):.2f}")
    print(f"Rendite Strategie: {kz.rendite(a.kapital, erg.depotwert[-1]):+.1f} %")
    print(f"Rendite Halten:    {kz.rendite(tage[0].schluss, tage[-1].schluss):+.1f} %")
    print(f"Max. Drawdown:     {kz.max_drawdown(erg.depotwert):.1f} %")

    zeichne(tage, erg, a.kurz, a.lang, a.kapital, a.bild)
    print(f"Grafik gespeichert: {a.bild}")


if __name__ == "__main__":
    main()
